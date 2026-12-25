"""List every tool of the three MCP servers and call a few, through a real MCP client session (in-process).

    python -m servers.try_servers
"""
import asyncio

from mcp import Client

from .common import payload
from .inprocess import servers


def text(result) -> str:
    return result.content[0].text if result.content else ""


async def main() -> None:
    for name, srv in servers().items():
        async with Client(srv) as c:
            tools = (await c.list_tools()).tools
            print(f"[{name}] " + ", ".join(f"{t.name}{' (read-only)' if t.annotations and t.annotations.read_only_hint else ' (WRITE)'}" for t in tools))
    s = servers(reset=False)
    async with Client(s["sap"]) as c:
        print("get_sales_order 5001 ->", payload(await c.call_tool("get_sales_order", {"order": "5001"})))
        r = await c.call_tool("get_business_partner", {"partner": "9999999"})
        print("get_business_partner 9999999 ->", r.is_error, text(r))
    async with Client(s["servicenow"]) as c:
        print("search_incidents 'VPN' ->", [i["number"] for i in payload(await c.call_tool("search_incidents", {"text": "VPN"}))])
        r = await c.call_tool("create_incident", {"short_description": "test", "caller_id": "paddy"})
        print("create_incident ->", r.is_error, text(r))
    async with Client(s["warranty"]) as c:
        print("get_warranty SN-ACME-0042 ->", payload(await c.call_tool("get_warranty", {"serial_number": "SN-ACME-0042"})))


if __name__ == "__main__":
    asyncio.run(main())
