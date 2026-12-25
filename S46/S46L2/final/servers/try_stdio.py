"""Start the ServiceNow MCP server as a separate process over stdio (the way an MCP host does) and call it.

    uvicorn mocks.mock_servicenow:app --port 9971        (first, in another terminal)
    python -m servers.try_stdio
"""
import asyncio
import sys

from mcp import Client, StdioServerParameters

from .common import ROOT, payload


async def main() -> None:
    params = StdioServerParameters(command=sys.executable, args=["-m", "servers.servicenow_mcp"], cwd=str(ROOT))
    async with Client(params) as c:
        print("server tools:", [t.name for t in (await c.list_tools()).tools])
        rows = payload(await c.call_tool("search_incidents", {"text": "payroll"}))
        print("search_incidents 'payroll':", [(r["number"], r["short_description"]) for r in rows])


if __name__ == "__main__":
    asyncio.run(main())
