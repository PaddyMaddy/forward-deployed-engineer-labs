"""Run the agent team on one incident.

python run.py INC0010002 --mock      (in-process mock ServiceNow, nothing else to start)
python run.py INC0010002             (ServiceNow at SN_BASE_URL: the mock on :8081 or your PDI)
"""
from __future__ import annotations

import argparse
import asyncio
from pathlib import Path

from mcp import Client

from agents.graph import build_graph
from agents.model import RuleBasedModel
from agents.rag import RunbookRAG, load
from mcp_servers import servicenow_mcp

ROOT = Path(__file__).resolve().parent


def use_mock() -> None:
    from fastapi.testclient import TestClient

    from servicenow import mock_servicenow
    mock_servicenow.reset()
    tc = TestClient(mock_servicenow.app, base_url="http://sn.local")
    tc.auth = ("paddy.admin", "change-me-locally")
    servicenow_mcp.HTTP = tc


async def run(number: str) -> dict:
    async with Client(servicenow_mcp.server) as mcp:          # in-process MCP; use a URL for Streamable HTTP
        graph = build_graph(mcp, RuleBasedModel(), RunbookRAG(load(ROOT / "data" / "runbooks")))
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
