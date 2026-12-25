import asyncio
import json

from mcp import Client

from agents.rag import RunbookRAG, load
from mcp_servers import servicenow_mcp
from run import ROOT, run


def incident(sn, number):
    return next(r for r in sn.DB["incident"].values() if r["number"] == number)


def test_mcp_server_lists_and_calls_tools():
    async def go():
        async with Client(servicenow_mcp.server) as c:
            names = sorted(t.name for t in (await c.list_tools()).tools)
            r = await c.call_tool("get_incident", {"number": "INC0010002"})
            bad = await c.call_tool("get_incident", {"number": "DROP TABLE"})
            return names, json.loads(r.content[0].text), bad.is_error
    names, inc, bad = asyncio.run(go())
    assert names == ["add_work_note", "get_incident", "search_incidents", "search_kb", "update_incident"]
    assert inc["number"] == "INC0010002" and bad


def test_runbook_rag_finds_and_abstains():
    rag = RunbookRAG(load(ROOT / "data" / "runbooks"))
    assert rag.search("VPN drops every 10 minutes for the Austin office")[0].id == "RB-NET-001"
    assert rag.search("Invoice approval email not received")[0] is None


def test_team_handles_vpn_incident(sn):
    out = asyncio.run(run("INC0010002"))
    assert out["done"][:3] == ["triage", "runbook", "servicenow"] and out["needs_change"] is True
    rec = incident(sn, "INC0010002")
    assert rec["assignment_group"] == "Network Ops" and rec["state"] == "2" and "RB-NET-001" in rec["work_notes"]
    assert out["trace"][0] == "supervisor -> triage" and out["trace"][-1] == "supervisor -> FINISH"


def test_no_runbook_means_human(sn):
    out = asyncio.run(run("INC0010003"))
    assert out["runbook"] is None and "needs a human engineer" in incident(sn, "INC0010003")["work_notes"]
