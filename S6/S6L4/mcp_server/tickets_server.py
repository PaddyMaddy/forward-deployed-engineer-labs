"""MCP server: gives coding agents read-only access to the PaddyMaddy sample ticket queue.

Run by the agent over stdio (see .mcp.json and .codex/config.toml); you can also start it by hand:
    python mcp_server/tickets_server.py
Built with the official MCP Python SDK 2.x (MCPServer, formerly FastMCP).
"""
from __future__ import annotations

import json
import os
from collections import Counter
from pathlib import Path

from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from pydantic import BaseModel

DATA = Path(os.getenv("TICKETS_FILE", Path(__file__).resolve().parent.parent / "data" / "tickets.json"))

mcp = MCPServer("paddymaddy-tickets", instructions="Read-only access to the PaddyMaddy sample service-desk queue.")


class Ticket(BaseModel):
    number: str
    short_description: str
    affected_users: int
    status: str
    category: str
    priority: str


class Stats(BaseModel):
    open: int
    by_category: dict[str, int]
    by_priority: dict[str, int]


def _tickets() -> list[Ticket]:
    return [Ticket(**t) for t in json.loads(DATA.read_text(encoding="utf-8"))]


@mcp.tool()
def search_tickets(query: str = "", status: str = "open", limit: int = 10) -> list[Ticket]:
    """Find tickets whose short description contains the query (case-insensitive). status: open, resolved or any."""
    q = query.lower()
    hits = [t for t in _tickets() if q in t.short_description.lower() and status in ("any", t.status)]
    return hits[: max(1, min(limit, 50))]


@mcp.tool()
def get_ticket(number: str) -> Ticket:
    """Return one ticket by its number, for example INC0010002."""
    for t in _tickets():
        if t.number == number.upper():
            return t
    raise ToolError(f"No ticket {number}")          # an expected failure: the agent sees the message, no traceback


@mcp.tool()
def ticket_stats() -> Stats:
    """Counts of open tickets by category and by priority."""
    open_ = [t for t in _tickets() if t.status == "open"]
    return Stats(open=len(open_), by_category=dict(Counter(t.category for t in open_)),
                 by_priority=dict(sorted(Counter(t.priority for t in open_).items())))


@mcp.resource("tickets://open")
def open_queue() -> str:
    """The open queue as plain text, one ticket per line."""
    return "\n".join(f"{t.number} {t.priority} {t.short_description}" for t in _tickets() if t.status == "open")


if __name__ == "__main__":
    mcp.run()          # stdio transport: the agent starts this process and talks over stdin/stdout
