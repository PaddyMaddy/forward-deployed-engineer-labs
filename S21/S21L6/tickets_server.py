"""PaddyMaddy tickets MCP server (MCP Python SDK 2.x, MCPServer):
- read tools, a write tool and a destructive tool with tool annotations
- validated inputs (Pydantic Field constraints become the JSON schema the client sees)
- a human approval (elicitation) before close_ticket, scopes checked per tool, an audit log of every call
- a resource template and a prompt
Run:  python tickets_server.py               stdio (for Claude Desktop, VS Code, MCP Inspector)
      python tickets_server.py --http 8000   Streamable HTTP at http://127.0.0.1:8000/mcp, bearer token required"""
from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path
from typing import Annotated, Literal

from mcp.server.auth.middleware.auth_context import get_access_token
from mcp.server.auth.provider import AccessToken
from mcp.server.auth.settings import AuthSettings
from mcp.server.mcpserver import AcceptedElicitation, ElicitationResult, Elicit, MCPServer, Resolve
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations
from pydantic import BaseModel, Field

HERE = Path(__file__).parent
AUDIT = HERE / "audit.jsonl"
TICKETS = {t["number"]: t for t in json.loads((HERE / "data" / "tickets.json").read_text())}
Number = Annotated[str, Field(pattern=r"^INC\d{7}$", description="Incident number, e.g. INC0010002")]


# ---------- security: who is calling, with which scopes ----------
class DemoTokenVerifier:
    """Checks bearer tokens. DEMO ONLY: tokens come from MCP_DEMO_TOKENS ("token=scope1 scope2;...").
    In production verify a JWT from your identity provider (Entra ID, Okta, Auth0...) or call its introspection endpoint."""

    def __init__(self):
        self.tokens = {}
        for item in filter(None, os.getenv("MCP_DEMO_TOKENS", "").split(";")):
            tok, scopes = item.split("=", 1)
            self.tokens[tok] = scopes.split()

    async def verify_token(self, token: str) -> AccessToken | None:
        if token not in self.tokens:
            return None
        return AccessToken(token=token, client_id="demo-client", scopes=self.tokens[token], expires_at=int(time.time()) + 3600)


def require(scope: str) -> str:
    """Over HTTP the bearer token must carry the scope. Over stdio the server runs as the local user (no token)."""
    tok = get_access_token()
    if tok is not None and scope not in tok.scopes:
        audit("access-check", {"scope": scope}, tok.client_id, outcome="denied")
        raise ToolError(f"missing scope {scope}")
    return tok.client_id if tok else "local-user (no token)"


def audit(tool: str, args: dict, who: str, outcome: str = "ok") -> None:
    with AUDIT.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps({"ts": time.strftime("%Y-%m-%dT%H:%M:%S"), "who": who, "tool": tool, "args": args, "outcome": outcome}) + "\n")


HTTP = "--http" in sys.argv
PORT = int(sys.argv[sys.argv.index("--http") + 1]) if HTTP else 0
mcp = MCPServer("paddymaddy-tickets", version="1.0.0",
                instructions="Tools for PaddyMaddy incidents. Closing a ticket always asks a human first.",
                **({"token_verifier": DemoTokenVerifier(),
                    "auth": AuthSettings(issuer_url="https://login.paddymaddy.com", resource_server_url=f"http://127.0.0.1:{PORT}/mcp",
                                         required_scopes=["tickets:read"])} if HTTP else {}))


# ---------- models (become the output schemas) ----------
class Ticket(BaseModel):
    number: str
    short_description: str
    priority: str
    state: str
    caller: str
    work_notes: list[str]


class SearchResult(BaseModel):
    count: int
    tickets: list[Ticket]


class Approval(BaseModel):
    approve: bool = Field(description="Close this ticket?")
    resolution_code: Literal["fixed", "workaround", "duplicate", "not_reproducible"] = "fixed"


# ---------- tools ----------
@mcp.tool(annotations=ToolAnnotations(title="Search tickets", readOnlyHint=True, openWorldHint=False))
def search_tickets(query: Annotated[str, Field(min_length=2, max_length=100)],
                   limit: Annotated[int, Field(ge=1, le=20)] = 5) -> SearchResult:
    """Find tickets whose description contains the query (case-insensitive)."""
    who = require("tickets:read")
    hits = [Ticket(**t) for t in TICKETS.values() if query.lower() in t["short_description"].lower()][:limit]
    audit("search_tickets", {"query": query, "limit": limit}, who)
    return SearchResult(count=len(hits), tickets=hits)


@mcp.tool(annotations=ToolAnnotations(title="Get ticket", readOnlyHint=True, openWorldHint=False))
def get_ticket(number: Number) -> Ticket:
    """Get one ticket by number."""
    who = require("tickets:read")
    if number not in TICKETS:
        raise ToolError(f"{number} not found")
    audit("get_ticket", {"number": number}, who)
    return Ticket(**TICKETS[number])


@mcp.tool(annotations=ToolAnnotations(title="Add work note", readOnlyHint=False, destructiveHint=False, idempotentHint=False))
def add_work_note(number: Number, note: Annotated[str, Field(min_length=3, max_length=500)]) -> Ticket:
    """Append a work note to a ticket."""
    who = require("tickets:write")
    if number not in TICKETS:
        raise ToolError(f"{number} not found")
    TICKETS[number]["work_notes"].append(note)
    audit("add_work_note", {"number": number, "chars": len(note)}, who)        # log metadata, not the note text
    return Ticket(**TICKETS[number])


def ask_approval(number: str) -> Elicit[Approval]:
    t = TICKETS.get(number, {})
    return Elicit(f"Close {number} ({t.get('short_description', '?')}, priority {t.get('priority', '?')})?", Approval)


@mcp.tool(annotations=ToolAnnotations(title="Close ticket", readOnlyHint=False, destructiveHint=True, idempotentHint=True))
def close_ticket(number: Number, approval: Annotated[ElicitationResult[Approval], Resolve(ask_approval)]) -> Ticket:
    """Close a ticket. A human must approve every close (the client shows a form)."""
    who = require("tickets:write")
    if number not in TICKETS:
        raise ToolError(f"{number} not found")
    if not (isinstance(approval, AcceptedElicitation) and approval.data.approve):
        audit("close_ticket", {"number": number}, who, outcome=f"not approved ({approval.action})")
        raise ToolError(f"closing {number} was not approved")
    TICKETS[number]["state"] = "Closed"
    TICKETS[number]["work_notes"].append(f"Closed ({approval.data.resolution_code}) after human approval")
    audit("close_ticket", {"number": number, "code": approval.data.resolution_code}, who)
    return Ticket(**TICKETS[number])


# ---------- a resource and a prompt ----------
@mcp.resource("tickets://{number}", mime_type="application/json")
def ticket_resource(number: str) -> str:
    """A ticket as JSON, for clients that attach context instead of calling tools."""
    return json.dumps(TICKETS[number], indent=1)


@mcp.prompt()
def triage(number: str) -> str:
    """A ready-made prompt to triage one ticket."""
    return f"Read ticket {number} with get_ticket, propose a priority and next step, and add a work note with your proposal."


if __name__ == "__main__":
    if HTTP:
        import uvicorn
        uvicorn.run(mcp.streamable_http_app(), host="127.0.0.1", port=PORT, log_level="warning")
    else:
        mcp.run()                     # stdio
