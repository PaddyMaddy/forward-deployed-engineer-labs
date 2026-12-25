import json
import time

from fastapi.testclient import TestClient

from app.main import app, get_queue
from app.queue import JobQueue
from app.signing import sign


def post(client, secret, msg_id, event, sig=None):
    body = json.dumps(event).encode()
    ts = int(time.time())
    return client.post("/webhooks/servicenow", content=body, headers={
        "webhook-id": msg_id, "webhook-timestamp": str(ts), "webhook-signature": sig or sign(secret, msg_id, ts, body)})


def make_client(r):
    q = JobQueue(r)
    app.dependency_overrides[get_queue] = lambda: q
    return TestClient(app), q


EVENT = {"type": "incident.created", "data": {"number": "INC0010101", "short_description": "VPN (sample)", "priority": 2}}


def test_first_delivery_is_queued_retries_are_duplicates(secret, r):
    client, q = make_client(r)
    first = post(client, secret, "msg_a", EVENT)
    again = [post(client, secret, "msg_a", EVENT) for _ in range(3)]
    assert first.status_code == 202 and first.json() == {"status": "queued", "id": "msg_a"}
    assert {x.status_code for x in again} == {200} and again[0].json()["status"] == "duplicate"
    assert q.stats()["ready"] == 1


def test_bad_signature_is_401_and_not_queued(secret, r):
    client, q = make_client(r)
    res = post(client, secret, "msg_b", EVENT, sig="v1,AAAA")
    assert res.status_code == 401 and q.stats()["ready"] == 0
    assert r.get("wh:seen:msg_b") is None          # a forged request must not burn the id


def test_admin_stats(secret, r):
    client, _ = make_client(r)
    assert client.get("/admin/stats").json() == {"ready": 0, "processing": 0, "retry": 0, "dlq": 0, "processed": 0}
