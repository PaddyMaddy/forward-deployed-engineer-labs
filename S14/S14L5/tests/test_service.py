import json
import sys

import httpx
import pytest
from fastapi.testclient import TestClient


def test_training_is_good_enough_to_ship(model_dir):
    m = json.loads((model_dir / "metrics.json").read_text())
    assert m["labels"] == ["access", "billing", "hardware", "network", "software"]
    assert m["accuracy"] >= 0.85 and m["n_examples"] == 120      # quality gate: no deploy below 85 %


@pytest.fixture
def client(model_dir, monkeypatch):
    monkeypatch.setenv("MODEL_DIR", str(model_dir))
    monkeypatch.setenv("POD_NAME", "ai-triage-test")
    monkeypatch.delenv("API_TOKEN", raising=False)
    sys.modules.pop("main", None)
    import main
    with TestClient(main.app) as c:          # runs the lifespan: the model is loaded
        yield c


def test_ready_only_after_the_model_loaded(client):
    assert client.get("/readyz").json() == {"status": "ready"}
    assert client.get("/version").json()["pod"] == "ai-triage-test"


def test_prediction_shape(client):
    body = client.post("/triage", json={"text": "Wi-Fi is very slow on floor 3"}).json()
    assert body["queue"] == "network" and 0 < body["confidence"] <= 1 and len(body["alternatives"]) == 2


def test_token_enforced(client, monkeypatch):
    monkeypatch.setenv("API_TOKEN", "pm-" + "y" * 20)
    assert client.post("/triage", json={"text": "vpn down"}).status_code == 401


def test_smoke_script_against_the_app(client):
    import smoke_test
    transport = httpx.MockTransport(lambda req: httpx.Response(**_forward(client, req)))
    assert smoke_test.smoke("http://ai.test", transport=transport) == 0


def _forward(client, req):
    r = client.request(req.method, req.url.path, content=req.content, headers={"content-type": "application/json"})
    return {"status_code": r.status_code, "content": r.content, "headers": {"content-type": "application/json"}}
