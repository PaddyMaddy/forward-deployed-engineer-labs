"""The triage API reads its settings from the environment, exactly as the Pod will provide them."""
import sys

import pytest
from fastapi.testclient import TestClient


def load(monkeypatch, **env):
    for k in ("API_TOKEN", "WARMUP_SECONDS", "POD_NAME", "MODEL_NAME"):
        monkeypatch.delenv(k, raising=False)
    for k, v in env.items():
        monkeypatch.setenv(k, v)
    sys.modules.pop("main", None)
    import main
    return main


def test_health_and_version_show_the_pod(monkeypatch):
    m = load(monkeypatch, POD_NAME="triage-api-7c9f8d6b5-x2kqp", MODEL_NAME="keyword-v1")
    c = TestClient(m.app)
    assert c.get("/healthz").json() == {"status": "ok"}
    assert c.get("/version").json() == {"version": "1.0.0", "model": "keyword-v1", "pod": "triage-api-7c9f8d6b5-x2kqp"}


def test_readiness_waits_for_warm_up(monkeypatch):
    c = TestClient(load(monkeypatch, WARMUP_SECONDS="60").app)
    r = c.get("/readyz")
    assert r.status_code == 503 and r.json() == {"status": "warming-up"}
    assert c.get("/healthz").status_code == 200          # alive, just not ready


@pytest.mark.parametrize("text,queue", [
    ("VPN keeps dropping in the Austin office", "network"),
    ("Locked out after MFA reset, cannot login", "access"),
    ("Laptop battery swelling", "hardware"),
    ("Refund for a double invoice payment", "billing"),
    ("Please order more coffee", "general"),
])
def test_triage_queues(monkeypatch, text, queue):
    c = TestClient(load(monkeypatch).app)
    body = c.post("/triage", json={"text": text}).json()
    assert body["queue"] == queue and 0 < body["confidence"] <= 0.95


def test_token_required_when_the_secret_is_set(monkeypatch):
    token = "pm-" + "x" * 24                 # built at run time: no key-shaped strings in the files
    c = TestClient(load(monkeypatch, API_TOKEN=token).app)
    assert c.post("/triage", json={"text": "vpn down"}).status_code == 401
    ok = c.post("/triage", json={"text": "vpn down"}, headers={"Authorization": f"Bearer {token}"})
    assert ok.status_code == 200 and ok.json()["queue"] == "network"


def test_bad_input_is_422(monkeypatch):
    assert TestClient(load(monkeypatch).app).post("/triage", json={"text": "x"}).status_code == 422


def test_work_endpoint_burns_cpu(monkeypatch):
    assert TestClient(load(monkeypatch).app).get("/work", params={"ms": 20}).json()["loops"] > 0
