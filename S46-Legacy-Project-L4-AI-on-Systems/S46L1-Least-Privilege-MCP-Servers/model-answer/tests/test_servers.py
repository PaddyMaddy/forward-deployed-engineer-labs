import asyncio

import pytest
from fastapi.testclient import TestClient
from mcp import Client
from mcp.server.mcpserver.exceptions import ToolError

import servers.common as common
from mocks import mock_sap_odata
from servers.common import RateLimiter, payload
from servers.inprocess import servers


def call(server: str, tool: str, args: dict):
    async def go():
        async with Client(servers()[server]) as c:
            return await c.call_tool(tool, args)
    return asyncio.run(go())


def test_tools_and_least_privilege_annotations():
    async def go():
        out = {}
        for name, srv in servers().items():
            async with Client(srv) as c:
                out.update({t.name: t.annotations.read_only_hint for t in (await c.list_tools()).tools})
        return out
    assert asyncio.run(go()) == {"search_incidents": True, "get_incident": True, "create_incident": False, "add_work_note": False,
                                 "list_sales_orders": True, "get_sales_order": True, "get_business_partner": True, "get_warranty": True,
                                 "list_blocked_orders": True}


def test_reads_return_only_allowed_fields():
    inc = payload(call("servicenow", "get_incident", {"number": "INC0010002"}))
    assert inc["short_description"].startswith("VPN") and "caller_id" not in inc
    order = payload(call("sap", "get_sales_order", {"order": "5001"}))
    assert order["DeliveryStatusText"] == "not yet processed" and order["RequestedDeliveryDate"] == "2026-11-24"
    assert [o["SalesOrder"] for o in payload(call("sap", "list_sales_orders", {"customer": "1000123"}))] == ["5001", "5002"]
    assert payload(call("warranty", "get_warranty", {"serial_number": "SN-ACME-0099"}))["status"] == "EXPIRED"


def test_blocked_orders_of_one_customer():
    found = payload(call("sap", "list_blocked_orders", {"customer": "1000123"}))
    assert [o["SalesOrder"] for o in found] == ["5001"]
    assert set(found[0]) == {"SalesOrder", "SoldToParty", "RequestedDeliveryDate", "DeliveryBlockReason"}


def test_the_third_quick_sap_call_is_refused():
    async def go():
        async with Client(servers()["sap"]) as c:
            return [await c.call_tool("get_sales_order", {"order": "5001"}) for _ in range(3)]
    first, second, third = asyncio.run(go())
    assert not first.is_error and not second.is_error
    assert third.is_error and "rate limit reached" in third.content[0].text


def test_writes_are_off_by_default_and_on_with_the_flag(monkeypatch):
    r = call("servicenow", "create_incident", {"short_description": "x", "caller_id": "paddy"})
    assert r.is_error and "writes are disabled" in r.content[0].text
    monkeypatch.setenv("ALLOW_WRITES", "true")
    created = payload(call("servicenow", "create_incident", {"short_description": "Order 5001 delayed", "caller_id": "paddy", "priority": "2"}))
    assert created["number"].startswith("INC") and created["priority"] == "2"


def test_errors_from_the_systems_are_clear():
    assert "SAP 404" in call("sap", "get_business_partner", {"partner": "9999999"}).content[0].text
    assert "SOAP fault: Unknown serial number" in call("warranty", "get_warranty", {"serial_number": "SN-NOPE"}).content[0].text


def test_sap_sandbox_mock_is_read_only_and_needs_a_key():
    c = TestClient(mock_sap_odata.app)
    assert c.get("/sap/opu/odata/sap/API_SALES_ORDER_SRV/A_SalesOrder").status_code == 401
    key = {"APIKey": "local-" + "test"}
    assert c.patch("/sap/opu/odata/sap/API_SALES_ORDER_SRV/A_SalesOrder('5001')", headers=key, json={}).status_code == 405


def test_rate_limiter_with_a_fake_clock():
    now = [0.0]
    rl = RateLimiter(rate=2.0, burst=2, clock=lambda: now[0])
    rl.take(); rl.take()
    with pytest.raises(ToolError, match="rate limit"):
        rl.take()
    now[0] += 0.5
    rl.take()


def test_every_call_is_logged(tmp_path):
    call("sap", "get_sales_order", {"order": "5003"})
    assert '"tool": "get_sales_order"' in common.CALL_LOG.read_text()
