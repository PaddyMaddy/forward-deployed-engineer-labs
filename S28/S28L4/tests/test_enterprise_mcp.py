"""The MCP server, tested in-process with the SDK's Client and the mocks wired in (no ports, no LLM)."""
import asyncio

import pytest
from fastapi.testclient import TestClient
from mcp import Client

import enterprise_mcp as em
import mock_sap_odata
import mock_servicenow
from clients.sap_client import SapODataClient
from clients.servicenow_client import ServiceNowClient


@pytest.fixture(autouse=True)
def wired():
    mock_servicenow.reset()
    em._clients["sn"] = ServiceNowClient("http://sn", "paddy.admin", "change-me-locally", TestClient(mock_servicenow.app))
    em._clients["sap"] = SapODataClient("http://sap/s4hanacloud/sap/opu/odata/sap", "k", TestClient(mock_sap_odata.app))


def run(coro):
    return asyncio.run(coro)


async def call(name, args=None):
    async with Client(em.mcp) as c:
        return await c.call_tool(name, args or {})


def test_tools_and_annotations():
    async def go():
        async with Client(em.mcp) as c:
            return {t.name: t for t in (await c.list_tools()).tools}
    tools = run(go())
    assert set(tools) == {"search_incidents", "get_business_partner", "credit_blocked_orders", "create_incident", "add_work_note"}
    assert tools["search_incidents"].annotations.read_only_hint is True
    assert tools["create_incident"].annotations.read_only_hint is False


def test_read_tools():
    r = run(call("credit_blocked_orders"))
    assert [o["order"] for o in r.structured_content["result"]] == ["4000002", "4000004"]
    r = run(call("search_incidents", {"text": "VPN"}))
    assert r.structured_content["result"][0]["number"] == "INC0010002"


def test_write_needs_confirmation():
    args = {"short_description": "Credit block on SAP order 4000002 (Acme Retail)", "priority": 2}
    preview = run(call("create_incident", args)).structured_content
    assert preview["status"] == "preview" and len(mock_servicenow.DB["incident"]) == 5
    done = run(call("create_incident", args | {"confirm": True})).structured_content
    assert done["status"] == "created" and done["number"] == "INC0010106"


def test_bad_input_is_a_tool_error_not_a_crash():
    r = run(call("get_business_partner", {"bp_id": "ACME; DROP"}))
    assert r.is_error and "digits only" in r.content[0].text
