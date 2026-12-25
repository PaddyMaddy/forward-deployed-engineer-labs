"""Change-management agent, built with Microsoft Agent Framework, served to other agents over A2A (change_agent/server.py).

It plans a normal change for a remediation the IT-ops team proposes: finds the next maintenance window and creates the
change request in ServiceNow. The chat client is injectable: ChangePlannerClient is the deterministic lab model; in
production use agent_framework.openai.OpenAIChatClient from the agent-framework-openai package (or the Azure OpenAI / Foundry client) with the same tools.
"""
from __future__ import annotations

import json
import os
import re

import httpx
from agent_framework import Agent, BaseChatClient, ChatResponse, Content, FunctionInvocationLayer, Message, tool

HTTP: httpx.Client | None = None
INSTRUCTIONS = ("You are PaddyMaddy's change manager. For each request: call next_change_window for the configuration item, "
                "then create_change_request with a clear implementation plan and backout plan. Reply with the change number, "
                "the window and the risk. Never approve or implement changes yourself.")
WINDOWS = {"vpn-gw-02": "Sun 02:00-04:00 CT", "payroll-app": "Sat 22:00-23:00 CT"}


def sn() -> httpx.Client:
    global HTTP
    if HTTP is None:
        HTTP = httpx.Client(base_url=os.getenv("SN_BASE_URL", "http://127.0.0.1:8081"), timeout=20,
                            auth=(os.getenv("SN_USER", "paddy.admin"), os.getenv("SN_PASSWORD", "change-me-locally")))
    return HTTP


@tool
def next_change_window(ci: str) -> str:
    """Return the next approved maintenance window for a configuration item."""
    return WINDOWS.get(ci, "next business day 20:00-21:00 CT")


@tool
def create_change_request(short_description: str, ci: str, risk: str, window: str, implementation_plan: str,
                          backout_plan: str, incident: str) -> str:
    """Create a normal change request in ServiceNow (state New, awaiting approval). Returns its number."""
    existing = sn().get("/api/now/table/change_request").json()["result"]
    number = f"CHG003{len(existing) + 1:04d}"      # a real instance numbers changes itself; the mock does not
    body = {"number": number, "type": "normal", "state": "-5", "short_description": short_description, "cmdb_ci": ci,
            "risk": risk, "start_date": window, "implementation_plan": implementation_plan, "backout_plan": backout_plan,
            "parent": incident, "requested_by": "itops-agents"}
    r = sn().post("/api/now/table/change_request", json=body)
    r.raise_for_status()
    return json.dumps({"number": number, "state": "New (awaiting approval)", "window": window, "risk": risk})


class ChangePlannerClient(FunctionInvocationLayer, BaseChatClient):
    """Deterministic lab model: window -> change request -> answer. Same tool-calling loop as a real model."""

    async def _inner_get_response(self, *, messages, stream, options, **kwargs):
        if stream:
            raise NotImplementedError("the lab model does not stream")
        request = next(m.text for m in messages if m.role == "user")
        results = [c for m in messages for c in m.contents if c.type == "function_result"]
        ci = (re.search(r"CI: ([\w-]+)", request) or [None, "unknown-ci"])[1]
        inc = (re.search(r"(INC\d{7})", request) or [None, ""])[1]
        if not results:
            reply = Content.from_function_call("w1", "next_change_window", arguments={"ci": ci})
        elif len(results) == 1:
            window = str(results[0].result)
            fix = (re.search(r"Remediation: (.*?)(?: Risk:|$)", request, re.S) or [None, request])[1].strip()
            reply = Content.from_function_call("c1", "create_change_request", arguments={
                "short_description": f"Restart service on {ci} ({inc})", "ci": ci, "risk": "low", "window": window,
                "implementation_plan": fix, "backout_plan": f"Fail over to the standby of {ci}; restore the previous configuration.",
                "incident": inc})
        else:
            chg = json.loads(str(results[-1].result))
            reply = Content.from_text(f"Created {chg['number']} for {ci}: {chg['state']}, window {chg['window']}, risk {chg['risk']}.")
        return ChatResponse(messages=[Message(role="assistant", contents=[reply])])


def build_agent(client=None) -> Agent:
    return Agent(client=client or ChangePlannerClient(), name="change-manager", instructions=INSTRUCTIONS,
                 tools=[next_change_window, create_change_request])
