"""Signed webhooks: accepted once, duplicates ignored, bad signatures and replays rejected."""
import json
import secrets
import time

import pytest
from fastapi.testclient import TestClient

import webhook_receiver as wh

SECRET = secrets.token_hex(16)          # made at run time: never commit a real secret


@pytest.fixture(autouse=True)
def env(monkeypatch):
    monkeypatch.setenv("WEBHOOK_SECRET", SECRET)
    wh.SEEN.clear()
    wh.EVENTS.clear()


client = TestClient(wh.app)
SN_EVENT = {"sys_id": "a" * 32, "sys_updated_on": "2026-11-30 10:15:00", "operation": "insert", "number": "INC0010106",
            "short_description": "Payroll export job failed overnight", "priority": "2"}


def post(source, payload, secret=SECRET, ts=None):
    body = json.dumps(payload).encode()
    ts = ts or str(int(time.time()))
    return client.post(f"/webhooks/{source}", content=body,
                       headers={"X-Timestamp": ts, "X-Signature": wh.sign(secret, ts, body), "Content-Type": "application/json"})


def test_servicenow_event_accepted_then_duplicate():
    first = post("servicenow", SN_EVENT).json()
    assert first["status"] == "accepted" and first["event"]["type"] == "incident.insert"
    assert post("servicenow", SN_EVENT).json()["status"] == "duplicate"


def test_salesforce_flow_callout():
    ev = {"eventId": "evt-001", "changeType": "UPDATE", "recordId": "500PM000001XyZ2YAK", "subject": "Invoice dispute for October", "priority": "High"}
    assert post("salesforce", ev).json()["event"]["type"] == "case.update"


def test_bad_signature_and_replay_rejected():
    assert post("servicenow", SN_EVENT, secret="wrong").status_code == 401
    assert post("servicenow", SN_EVENT, ts=str(int(time.time()) - 3600)).status_code == 401
