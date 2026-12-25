"""Run the agent team on one incident.

python run.py INC0010002 --mock      (in-process mock ServiceNow and change agent, nothing else to start)
python run.py INC0010002             (ServiceNow at SN_BASE_URL, change agent at CHANGE_AGENT_URL, both running)
"""
from __future__ import annotations

import argparse
import asyncio
import os
from pathlib import Path

import httpx

from mcp import Client

from agents.change_node import make_change_node
from agents.graph import WORKERS_A2A, build_graph

import logging  # noqa: E402
for _name in ("a2a", "agent_framework", "httpx"):
    logging.getLogger(_name).setLevel(logging.WARNING)
from agents.model import RuleBasedModel
from agents.rag import RunbookRAG, load
from mcp_servers import servicenow_mcp

ROOT = Path(__file__).resolve().parent


A2A_HTTP: httpx.AsyncClient | None = None          # set by use_mock(): talks to the change agent in-process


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


async def run(number: str) -> dict:
    url = os.getenv("CHANGE_AGENT_URL", "http://127.0.0.1:9101/")
    async with Client(servicenow_mcp.server) as mcp:          # in-process MCP; use a URL for Streamable HTTP
        graph = build_graph(mcp, RuleBasedModel(), RunbookRAG(load(ROOT / "data" / "runbooks")), workers=WORKERS_A2A,
                            extra_nodes={"change": make_change_node(mcp, url, A2A_HTTP)})
        return await graph.ainvoke({"number": number}, {"recursion_limit": 25})


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("number")
    ap.add_argument("--mock", action="store_true")
    a = ap.parse_args()
    if a.mock:
        use_mock()
    out = asyncio.run(run(a.number))
    print("\n".join(out["trace"]))
    print("\nwork note:", out.get("note", "-"))


if __name__ == "__main__":
    main()
