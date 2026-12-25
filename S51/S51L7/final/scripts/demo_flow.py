"""The whole claims flow in one process (mocks for CLM-1998, ServiceNow and SAP): python scripts/demo_flow.py"""
from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

import httpx
from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from claims_api.app import create_app
from claims_api.auth import Actor  # noqa: E402
from facade.app import create_app as facade_app  # noqa: E402
from integrations import mock_payments  # noqa: E402
from legacy.clm1998 import app as legacy_app  # noqa: E402
from mcp_server import claims_tools  # noqa: E402
from new_service.claims_status import create_app as new_app  # noqa: E402
from servicenow import mock_servicenow  # noqa: E402


def wire() -> None:
    tmp = Path(tempfile.mkdtemp())
    (tmp / "flags.json").write_text(json.dumps({"claim_status": {"mode": "canary", "new_percent": 10}}))
    fac = facade_app(httpx.AsyncClient(transport=httpx.ASGITransport(app=legacy_app), base_url="http://l"),
                     httpx.AsyncClient(transport=httpx.ASGITransport(app=new_app()), base_url="http://n"), tmp / "flags.json", tmp / "p.jsonl")
    sn = TestClient(mock_servicenow.app, base_url="http://sn")
    sn.auth = ("paddy.admin", "change-me-locally")
    claims_tools.CLIENTS.update(servicenow=sn, payments=TestClient(mock_payments.app, base_url="http://pay"), facade=TestClient(fac, base_url="http://f"))


if __name__ == "__main__":
    import logging
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("httpx2").setLevel(logging.WARNING)
    wire()
    who = {"tenant": "pm-retail"}                          # the signed-in adjuster's business unit (later from SSO)
    with TestClient(create_app(actor=lambda: Actor(user="maddy@paddymaddy.com", tenant=who["tenant"], roles=["Claims.Adjuster"]))) as c:
        for p in ("CP-001", "CP-002", "CP-003"):
            who["tenant"] = "pm-partners" if p == "CP-003" else "pm-retail"     # each adjuster works in one business unit
            cl = c.post("/claims/intake", json={"pack": p}).json()
            print(f"{p} -> {cl['id']} tenant={cl['tenant']} route={cl['route']} payable=${cl['payable']:,} siu_ticket={cl['siu_ticket']}")
            if cl["route"] == "fast_track":
                out = c.post(f"/claims/{cl['id']}/decision", json={"action": "approve", "reason": "photos match the estimate"}).json()
                print(f"   approved by {out['decisions'][-1]['by']} -> status={out['status']} SAP document {out['payment_doc']}")
        who["tenant"] = "pm-retail"
        print("legacy status MC-2026-000103 via the facade:", c.get("/claims/MC-2026-900001/legacy-status/MC-2026-000103").json())
        print("pm-retail work queue:", [(r["id"], r["route"], r["status"]) for r in c.get("/claims").json()])
