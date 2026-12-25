"""Exercise the server the way an MCP host does: list, call, get refused, ask for approval.
python client_demo.py               in process (no network)
python client_demo.py --stdio       launches tickets_server.py as a subprocess over stdio
python client_demo.py --http 8000   talks to a running HTTP server with bearer tokens (start it first, see COMMANDS.md)"""
import asyncio
import json
import sys

from mcp import Client, MCPError, StdioServerParameters
from mcp.types import ElicitResult

DECISION = {"approve": True}


async def approver(context, params):
    """What the host shows the human: the message and a form built from requested_schema."""
    print(f"  [approval form] {params.message}  fields={list(params.requested_schema['properties'])}  -> approve={DECISION['approve']}")
    if not DECISION["approve"]:
        return ElicitResult(action="decline")
    return ElicitResult(action="accept", content={"approve": True, "resolution_code": "fixed"})


async def call(c, name, args):
    try:
        r = await c.call_tool(name, args)
    except MCPError as e:
        print(f"  {name}: MCPError {e}")
        return
    text = json.dumps(r.structured_content) if r.structured_content else r.content[0].text
    print(f"  {name}({json.dumps(args)}) -> {'ERROR ' if r.is_error else ''}{text[:150]}")


async def session(c, label):
    print(f"== {label}")
    tools = (await c.list_tools()).tools
    for t in tools:
        a = t.annotations
        print(f"  tool {t.name:<14} readOnly={a.read_only_hint} destructive={a.destructive_hint}  args={list(t.input_schema['properties'])}")
    await call(c, "search_tickets", {"query": "vpn"})
    await call(c, "get_ticket", {"number": "INC10"})                       # rejected by the schema pattern
    await call(c, "add_work_note", {"number": "INC0010002", "note": "Checked the firewall logs: UDP 4500 blocked."})
    await call(c, "close_ticket", {"number": "INC0010002"})
    DECISION["approve"] = False
    await call(c, "close_ticket", {"number": "INC0010003"})
    DECISION["approve"] = True
    res = await c.read_resource("tickets://INC0010002")
    print("  resource tickets://INC0010002 state:", json.loads(res.contents[0].text)["state"])


async def http(port):
    import httpx2
    from mcp.client.streamable_http import streamable_http_client
    url = f"http://127.0.0.1:{port}/mcp"
    for label, token in [("HTTP without a token", None), ("HTTP read-only token", "demo-read-token"), ("HTTP read+write token", "demo-write-token")]:
        headers = {"Authorization": f"Bearer {token}"} if token else {}
        try:
            async with httpx2.AsyncClient(headers=headers, timeout=30) as hc:
                async with Client(streamable_http_client(url, http_client=hc), elicitation_callback=approver) as c:
                    print(f"== {label}")
                    await call(c, "search_tickets", {"query": "laptop"})
                    await call(c, "add_work_note", {"number": "INC0010004", "note": "Battery swap booked for 14:00."})
        except Exception as e:
            print(f"== {label}\n  refused: the server answered HTTP 401 Unauthorized before any MCP message ({type(e).__name__})")


async def main():
    if "--http" in sys.argv:
        await http(int(sys.argv[sys.argv.index("--http") + 1]))
    elif "--stdio" in sys.argv:
        params = StdioServerParameters(command=sys.executable, args=["tickets_server.py"])
        async with Client(params, elicitation_callback=approver) as c:
            await session(c, "stdio subprocess")
    else:
        from tickets_server import mcp
        async with Client(mcp, elicitation_callback=approver) as c:
            await session(c, "in process")


if __name__ == "__main__":
    asyncio.run(main())
