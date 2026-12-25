"""The MCP server tested two ways: in-process (fast) and over stdio, exactly as a coding agent starts it."""
import sys
from pathlib import Path

import anyio
from mcp import Client, StdioServerParameters

from mcp_server import tickets_server

ROOT = Path(__file__).resolve().parent.parent


async def _in_process():
    async with Client(tickets_server.mcp) as c:
        names = sorted(t.name for t in (await c.list_tools()).tools)
        stats = (await c.call_tool("ticket_stats", {})).structured_content
        vpn = (await c.call_tool("search_tickets", {"query": "vpn"})).structured_content["result"]
        missing = await c.call_tool("get_ticket", {"number": "INC9999999"})
        return names, stats, vpn, missing


def test_tools_in_process():
    names, stats, vpn, missing = anyio.run(_in_process)
    assert names == ["get_ticket", "search_tickets", "ticket_stats"]
    assert stats == {"open": 6, "by_category": {"payroll": 1, "network": 1, "general": 2, "hardware": 1, "access": 1},
                     "by_priority": {"P1": 2, "P2": 1, "P3": 2, "P4": 1}}
    assert [t["number"] for t in vpn] == ["INC0010002"]
    assert missing.is_error and "No ticket INC9999999" in missing.content[0].text


async def _over_stdio():
    params = StdioServerParameters(command=sys.executable, args=[str(ROOT / "mcp_server" / "tickets_server.py")])
    async with Client(params) as c:
        r = await c.call_tool("get_ticket", {"number": "inc0010004"})
        res = await c.read_resource("tickets://open")
        return r.structured_content, res.contents[0].text


def test_over_stdio_like_an_agent():
    ticket, queue = anyio.run(_over_stdio)
    assert ticket["short_description"] == "Laptop battery swelling" and ticket["priority"] == "P1"
    assert queue.splitlines()[0] == "INC0010001 P3 Payroll export job failed overnight"
