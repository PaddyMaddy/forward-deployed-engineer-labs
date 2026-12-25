import asyncio
import json
import sqlite3

import pytest

import enterprise_tools as et
import mock_servicenow
from seed_incident import seed
from setup_db import create


@pytest.fixture(autouse=True)
def fresh():
    mock_servicenow.reset()
    create()
    seed()


def test_preconditions_reject_bad_input():
    with pytest.raises(et.ToolError, match="not an incident number"):
        et.get_incident("INC-1; DROP TABLE")
    with pytest.raises(et.ToolError, match="outside the contracts folder"):
        et.read_contract("../internal-note.txt")
    assert et.query_orders("x' OR '1'='1").count == 0           # parameters: the injection is just a strange name


def test_database_tool_is_read_only():
    con = sqlite3.connect(f"file:{et.DATA / 'orders.db'}?mode=ro", uri=True)
    with pytest.raises(sqlite3.OperationalError, match="readonly"):
        con.execute("DELETE FROM orders")
    con.close()


def test_typed_results():
    r = et.query_orders("Acme Retail (sample)", "pending")
    assert (r.count, r.total_usd, [o.order_id for o in r.orders]) == (2, 23850, ["SO-1002", "SO-1003"])
    assert et.get_incident("INC0010201").priority == "2"


def test_openai_agents_sdk_run_returns_a_typed_report():
    from agents import Runner, set_tracing_disabled
    from openai_agents_app import build_agent
    from scripted_model import ScriptedModel
    set_tracing_disabled(True)
    res = Runner.run_sync(build_agent(ScriptedModel()), "Customer escalation on INC0010201: what is at stake?")
    rep = res.final_output
    assert isinstance(rep, et.TriageReport)
    assert (rep.pending_orders, rep.value_at_risk_usd, rep.resolve_within_hours, rep.credit_per_late_hour_pct) == (2, 23850, 6, 2.0)


def test_function_tool_schemas_are_strict_and_errors_go_back_to_the_model():
    from agents.tool_context import ToolContext
    from openai_agents_app import read_contract, query_orders
    assert query_orders.params_json_schema["additionalProperties"] is False and query_orders.strict_json_schema
    ctx = ToolContext(context=None, tool_name="read_contract", tool_call_id="t1", tool_arguments='{"name": "../internal-note.txt"}')
    out = asyncio.run(read_contract.on_invoke_tool(ctx, '{"name": "../internal-note.txt"}'))
    assert "outside the contracts folder" in out                 # the model gets the message, the run does not crash


def test_claude_sdk_tools_over_in_process_mcp():
    from mcp import Client
    from claude_agent_app import SERVER, only_our_tools

    async def go():
        async with Client(SERVER["instance"]) as c:
            names = [t.name for t in (await c.list_tools()).tools]
            r = await c.call_tool("query_orders", {"customer": "Acme Retail (sample)", "status": "pending"})
            return names, json.loads(r.content[0].text)
    names, data = asyncio.run(go())
    assert names == ["get_incident", "query_orders", "read_contract"] and data["total_usd"] == 23850
    assert asyncio.run(only_our_tools("Bash", {"command": "rm -rf /"}, None)).behavior == "deny"
    assert asyncio.run(only_our_tools("mcp__paddymaddy__read_contract", {}, None)).behavior == "allow"
