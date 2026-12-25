"""Exceptions, retries, dead letters and the audit trail."""
import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.api import create_app
from app.audit import AuditLog
from app.exceptions import DeadLetter, route_for, with_retries
from app.sap_client import SapClient, SapError
from app.store import Queue
from sap_mock import mock_sap

ROOT = Path(__file__).resolve().parents[1]
INV = ROOT / "data" / "invoices"
R = {"X-Reviewer": "maddy@paddymaddy.com"}


def sap_client():
    tc = TestClient(mock_sap.app, base_url="http://sap.local")
    tc.auth = ("ap.bot", "change-me-locally")
    return tc


@pytest.fixture()
def env(tmp_path):
    mock_sap.reset()
    sleeps = []
    audit = AuditLog(tmp_path / "audit.jsonl")
    app = create_app(sap=SapClient(sap_client()), queue=Queue(), inbox=tmp_path / "in", audit=audit, sleep=sleeps.append)
    with TestClient(app) as c:
        yield c, audit, sleeps


def upload(c, name):
    with open(INV / name, "rb") as fh:
        return c.post("/invoices", files={"file": (name, fh, "application/pdf")}).json()


def test_routes_by_problem():
    assert route_for(["TOTAL_MISMATCH"]).queue == "ap-data"
    assert route_for(["LOW_CONFIDENCE", "M8/108"]).queue == "duplicates"
    assert route_for(["QTY_OVER_GR"]).owner == "Warehouse receiving"


def test_retry_then_success_and_then_dead_letter():
    calls, sleeps = [], []

    def flaky():
        calls.append(1)
        if len(calls) < 3:
            raise SapError(503, "SY/530", "Service temporarily unavailable")
        return "ok"
    assert with_retries(flaky, sleep=sleeps.append) == "ok" and sleeps == [0.5, 1.0]
    with pytest.raises(DeadLetter):
        with_retries(lambda: (_ for _ in ()).throw(SapError(503, "SY/530", "down")), sleep=lambda s: None)
    with pytest.raises(SapError):                       # a business error is never retried
        with_retries(lambda: (_ for _ in ()).throw(SapError(400, "M8/108", "duplicate")), sleep=lambda s: None)


def test_transient_sap_outage_is_retried(env):
    c, audit, sleeps = env
    mock_sap.STATE["fail_next"] = 2
    r = upload(c, "INV-2026-0418.pdf")
    assert r["status"] == "posted" and sleeps == [0.5, 1.0]
    assert [x["event"] for x in audit.records()] == ["received", "retry", "retry", "posted"]


def test_long_outage_goes_to_dead_letter_and_replays(env):
    c, audit, _ = env
    mock_sap.STATE["fail_next"] = 3
    r = upload(c, "INV-2026-0418.pdf")
    assert r["status"] == "dead-letter" and r["queue"] == "dead-letter"
    out = c.post("/dead-letter/replay", headers=R).json()
    assert out == {"replayed": 1, "results": ["posted"]}


def test_exceptions_land_in_owner_queues_with_sla(env):
    c, audit, _ = env
    upload(c, "INV-2026-0418.pdf")
    dup = upload(c, "INV-2026-0418.pdf")
    tot = upload(c, "INV-2026-0419.pdf")
    nopo = upload(c, "BC-77812.pdf")
    assert (dup["queue"], tot["queue"], nopo["queue"]) == ("duplicates", "ap-data", "non-po")
    assert c.get("/exceptions").json() == {"duplicates": {"open": 1, "overdue": 0}, "ap-data": {"open": 1, "overdue": 0}, "non-po": {"open": 1, "overdue": 0}}


def test_audit_chain_detects_tampering(env, tmp_path):
    c, audit, _ = env
    r = upload(c, "INV-2026-0419.pdf")
    c.put(f"/invoices/{r['id']}/fields", headers=R, json={"fields": {"total": "562.90"}})
    c.post(f"/invoices/{r['id']}/approve", headers=R)
    assert c.get("/audit/verify").json() == {"ok": True, "first_bad_record": None, "records": 5}
    lines = audit.path.read_text().splitlines()
    rec = json.loads(lines[2])
    assert rec["event"] == "corrected" and rec["data"]["after"] == {"total": "562.90"}
    rec["data"]["after"]["total"] = "5629.00"                     # someone edits the log afterwards
    lines[2] = json.dumps(rec, sort_keys=True)
    audit.path.write_text("\n".join(lines) + "\n")
    assert c.get("/audit/verify").json()["first_bad_record"] == 3
