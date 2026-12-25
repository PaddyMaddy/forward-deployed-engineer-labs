import asyncio

import finance_mcp_server
import inventory_agent
from run_assistant import REQUEST, main


def setup_function():
    finance_mcp_server.POS.clear()
    inventory_agent.STOCK["LAP-STD-14"]["reserved"] = 3


def test_out_of_stock_goes_to_finance_and_needs_approval():
    s = asyncio.run(main(REQUEST, approve=True))
    assert s["findings"]["available"] == 0 and s["findings"]["quote"]["total_usd"] == 12800
    assert "PO-2026-0001" in s["answer"] and "approved by Maddy" in s["answer"]
    assert finance_mcp_server.POS[0]["approved_by"] == "Maddy"


def test_denied_purchase_creates_nothing():
    s = asyncio.run(main(REQUEST, approve=False))
    assert s["answer"].startswith("Purchase not approved") and finance_mcp_server.POS == []


def test_in_stock_needs_no_purchase():
    s = asyncio.run(main("We need 3 standard laptops for interns (REQ-8121).", approve=True))
    assert s["answer"].startswith("3 x LAP-STD-14 are in stock") and finance_mcp_server.POS == []


def test_mcp_server_refuses_unapproved_large_orders():
    async def go():
        from mcp import Client
        async with Client(finance_mcp_server.mcp) as c:
            return await c.call_tool("create_purchase_order", {"sku": "LAP-DEV-16", "quantity": 4, "cost_center": "IT"})
    r = asyncio.run(go())
    assert r.is_error and "approved_by is required" in r.content[0].text
