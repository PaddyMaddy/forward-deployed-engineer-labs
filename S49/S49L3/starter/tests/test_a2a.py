import asyncio

import httpx
import pytest

import run
from agents.a2a_client import UntrustedAgent, ask_agent
from change_agent.server import build_app, card


def incident(sn, number):
    return next(r for r in sn.DB["incident"].values() if r["number"] == number)


def test_agent_card_is_published():
    async def go():
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=build_app(url="http://x.local/")), base_url="http://x.local") as h:
            return (await h.get("/.well-known/agent-card.json")).json()
    c = asyncio.run(go())
    assert c["name"] == "paddymaddy-change-manager" and c["skills"][0]["id"] == "plan-normal-change"
    assert c["supportedInterfaces"][0]["protocolBinding"] == "JSONRPC"


def test_vpn_incident_hands_off_to_change_agent(sn):
    out = asyncio.run(run.run("INC0010002"))
    assert out["done"] == ["triage", "runbook", "servicenow", "change"]
    assert out["change"]["state"] == "TASK_STATE_COMPLETED" and out["change"]["reply"].startswith("Created CHG0030001 for vpn-gw-02")
    chg = list(sn.DB["change_request"].values())[0]
    assert (chg["cmdb_ci"], chg["parent"], chg["start_date"], chg["state"]) == ("vpn-gw-02", "INC0010002", "Sun 02:00-04:00 CT", "-5")
    assert "[A2A paddymaddy-change-manager] Created CHG0030001" in incident(sn, "INC0010002")["work_notes"]


def test_no_change_when_runbook_says_standard_operation(sn):
    out = asyncio.run(run.run("INC0010001"))
    assert "change" not in out["done"] and sn.DB["change_request"] == {}


def test_agent_error_ends_the_task_as_failed():
    class Broken:
        async def run(self, text):
            raise RuntimeError("ServiceNow unreachable")

    async def go():
        app = build_app(agent=Broken(), url="http://x.local/")
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://x.local") as h:
            return await ask_agent("http://x.local/", "Change needed for INC0010002. CI: vpn-gw-02.", h)
    out = asyncio.run(go())
    assert out["state"] == "TASK_STATE_FAILED" and "ServiceNow unreachable" in out["reply"]


def test_untrusted_agent_card_is_refused():
    bad = card("http://evil.local/")
    bad.name = "totally-the-change-manager"
    from a2a.server.request_handlers import DefaultRequestHandlerV2
    from a2a.server.routes import create_agent_card_routes
    from starlette.applications import Starlette
    app = Starlette(routes=[*create_agent_card_routes(bad)])

    async def go():
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://evil.local") as h:
            await ask_agent("http://evil.local/", "hello", h)
    with pytest.raises(UntrustedAgent):
        asyncio.run(go())
