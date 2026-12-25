"""Run the guarded agent team on one incident.

python run.py INC0010002 --mock                 approve the A2A hand-off when asked (prompt)
python run.py INC0010002 --mock --approve yes   approve automatically (lab) | --approve no
python run.py INC0010002 --mock --approve yes --rollback   then undo everything this run wrote
"""
from __future__ import annotations

import argparse
import asyncio
import json
import logging
import os
import uuid
from pathlib import Path

import httpx
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command, interrupt
from mcp import Client

from agents.change_node import make_change_node
from agents.graph import WORKERS_A2A, build_graph
from agents.guardrails import Guard, PolicyViolation, fingerprint, screen
from agents.model import RuleBasedModel
from agents.rag import RunbookRAG, load
from mcp_servers import servicenow_mcp

for _name in ("a2a", "agent_framework", "httpx"):
    logging.getLogger(_name).setLevel(logging.WARNING)
ROOT = Path(__file__).resolve().parent
A2A_HTTP: httpx.AsyncClient | None = None


def use_mock() -> None:
    global A2A_HTTP
    from fastapi.testclient import TestClient

    from change_agent import agent as change_agent
    from change_agent.server import build_app
    from servicenow import mock_ext
    mock_ext.reset()
    tc = TestClient(mock_ext.app, base_url="http://sn.local")
    tc.auth = ("paddy.admin", "change-me-locally")
    servicenow_mcp.HTTP = change_agent.HTTP = tc
    os.environ["CHANGE_AGENT_URL"] = "http://change-agent.local/"
    A2A_HTTP = httpx.AsyncClient(transport=httpx.ASGITransport(app=build_app(url="http://change-agent.local/")),
                                 base_url="http://change-agent.local")


def _leaf(eg: BaseException) -> BaseException:
    while isinstance(eg, BaseExceptionGroup):
        eg = eg.exceptions[0]
    return eg


async def run(number: str, **kw) -> dict:
    """Run the team; a policy violation surfaces as PolicyViolation (not wrapped in the MCP client's task group)."""
    try:
        return await _run(number, **kw)
    except BaseExceptionGroup as eg:
        pv = eg.subgroup(PolicyViolation)
        raise (_leaf(pv) if pv else _leaf(eg)) from None


async def _run(number: str, approve=lambda request: True, rollback: bool = False, guard: Guard | None = None,
               rag: RunbookRAG | None = None, ask=None) -> dict:
    guard = guard or Guard()
    guard.approver = lambda request: interrupt(request)       # a risky tool call pauses the graph for a human
    url = os.getenv("CHANGE_AGENT_URL", "http://127.0.0.1:9101/")
    async with Client(servicenow_mcp.server) as mcp:
        pinned = json.loads((ROOT / "config" / "mcp_pins.json").read_text(encoding="utf-8"))["servicenow"]
        if fingerprint((await mcp.list_tools()).tools) != pinned:
            raise PolicyViolation("ASI04", "the ServiceNow MCP tool list changed since it was reviewed (re-pin after review)")
        change = make_change_node(mcp, url, A2A_HTTP, call=guard.call, **({"ask": ask} if ask else {}))
        graph = build_graph(mcp, RuleBasedModel(), rag or RunbookRAG(load(ROOT / "data" / "runbooks")), workers=WORKERS_A2A,
                            extra_nodes={"change": change}, call=guard.call, screen=screen, checkpointer=InMemorySaver())
        run_id = f"{number}-{uuid.uuid4().hex[:6]}"
        cfg = {"configurable": {"thread_id": run_id}, "recursion_limit": 25}
        out = await graph.ainvoke({"number": number}, cfg)
        approvals = []
        while "__interrupt__" in out:
            request = out["__interrupt__"][0].value
            ok = bool(approve(request))
            approvals.append({"request": request, "approved": ok})
            out = await graph.ainvoke(Command(resume=ok), cfg)
        out = {**out, "approvals": approvals, "blocked": guard.blocked, "run_id": run_id}
        if rollback:
            out["rolled_back"] = await guard.rollback(mcp, run_id)
        return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("number")
    ap.add_argument("--mock", action="store_true")
    ap.add_argument("--approve", choices=["yes", "no", "ask"], default="ask")
    ap.add_argument("--rollback", action="store_true")
    a = ap.parse_args()
    if a.mock:
        use_mock()

    def approve(req: dict) -> bool:
        print(f"\nAPPROVAL NEEDED: {json.dumps(req, indent=1)}")
        return input("approve? [y/N] ").strip().lower() == "y" if a.approve == "ask" else a.approve == "yes"
    out = asyncio.run(run(a.number, approve=approve, rollback=a.rollback))
    print("\n".join(out["trace"]))
    print("\nwork note:", out.get("note", "-"))
    for line in out.get("rolled_back", []):
        print("rollback:", line)


if __name__ == "__main__":
    main()
