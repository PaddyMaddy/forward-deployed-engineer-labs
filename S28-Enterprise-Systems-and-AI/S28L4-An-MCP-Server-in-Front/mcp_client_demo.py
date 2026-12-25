"""A tiny MCP client: list the tools, then call them the way an AI host would.

    python mcp_client_demo.py                          # in-process (no ports): needs the mocks running on 8081/8082
    python mcp_client_demo.py http://127.0.0.1:8000/mcp  # against the server started with --http
"""
from __future__ import annotations

import asyncio
import json
import sys

from mcp import Client


def text(result) -> str:
    if result.structured_content is not None:
        return json.dumps(result.structured_content.get("result", result.structured_content))
    return " ".join(getattr(c, "text", "") for c in result.content)


async def main(target) -> None:
    async with Client(target) as client:
        tools = await client.list_tools()
        print("TOOLS:", ", ".join(t.name for t in tools.tools), flush=True)
        for name, args in [("credit_blocked_orders", {}), ("get_business_partner", {"bp_id": "1000101"}),
                           ("search_incidents", {"text": "VPN"}),
                           ("create_incident", {"short_description": "Credit block on SAP order 4000002 (Acme Retail)", "priority": 2}),
                           ("create_incident", {"short_description": "Credit block on SAP order 4000002 (Acme Retail)", "priority": 2, "confirm": True}),
                           ("get_business_partner", {"bp_id": "ACME; DROP"})]:
            r = await client.call_tool(name, args)
            print(f"{name}{' ERROR' if r.is_error else ''}: {text(r)[:160]}", flush=True)


if __name__ == "__main__":
    if len(sys.argv) > 1:
        asyncio.run(main(sys.argv[1]))
    else:
        import enterprise_mcp
        asyncio.run(main(enterprise_mcp.mcp))
