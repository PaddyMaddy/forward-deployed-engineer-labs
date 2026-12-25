import json

import pytest
from fastapi.testclient import TestClient
from langchain_core.language_models.fake_chat_models import FakeListChatModel
from langchain_core.output_parsers import StrOutputParser

from app import deps, llm
from app.config import Settings
from app.main import app

BODY = {"title": "VPN drops every 10 minutes", "description": "Austin office, since the client update."}


@pytest.fixture
def client():
    deps._store.__init__()
    app.dependency_overrides.clear()
    return TestClient(app)


def test_local_chain_is_deterministic(client):
    r = client.post("/v1/summarize", json=BODY, headers={"X-Request-ID": "req-123"})
    assert r.status_code == 200 and r.headers["x-request-id"] == "req-123" and float(r.headers["x-process-time-ms"]) >= 0
    assert r.json() == {"summary": "VPN drops every 10 minutes. Austin office, since the client update. "
                                   "Category: network. Priority: P2.", "request_id": "req-123"}


def test_override_the_model_in_tests(client):
    fake = llm.PROMPT.partial(max_words="40") | FakeListChatModel(responses=["Short canned answer."]) | StrOutputParser()
    app.dependency_overrides[deps.get_chain] = lambda: fake
    assert client.post("/v1/summarize", json=BODY).json()["summary"] == "Short canned answer."


def test_stream_sends_tokens_then_done(client):
    with client.stream("POST", "/v1/summarize/stream", json=BODY) as r:
        assert r.headers["content-type"].startswith("text/event-stream")
        events = [line for line in r.iter_lines() if line.startswith(("event:", "data:"))]
    tokens = [json.loads(e[5:])["token"] for e in events if e.startswith("data:") and "token" in e]
    assert "".join(tokens).endswith("Category: network. Priority: P2.") and events[-2:] == ["event: done", 'data: {"finished": true}']


def test_batch_and_limits(client):
    r = client.post("/v1/summarize/batch", json=[BODY, {"title": "Laptop battery swelling"}])
    assert r.json()[1] == "Laptop battery swelling. Category: hardware. Priority: P1."
    assert client.post("/v1/summarize/batch", json=[BODY] * 21).status_code == 413


def test_dependencies_validate_and_authorise(client):
    assert client.get("/v1/tickets?limit=500").status_code == 422          # Pagination dependency
    t = {"title": "Printer jam on floor 2", "requester": "maddy@paddymaddy.com"}
    assert client.post("/v1/tickets", json=t).status_code == 401           # no X-Agent
    tid = client.post("/v1/tickets", json=t, headers={"X-Agent": "Maddy"}).json()["id"]
    assert client.get(f"/v1/tickets/{tid}/summary").json()["summary"].endswith("Category: hardware. Priority: P3.")


def test_cors_preflight(client):
    r = client.options("/v1/summarize", headers={"Origin": "http://localhost:5173", "Access-Control-Request-Method": "POST"})
    assert r.status_code == 200 and r.headers["access-control-allow-origin"] == "http://localhost:5173"
    r = client.options("/v1/summarize", headers={"Origin": "https://example.com", "Access-Control-Request-Method": "POST"})
    assert r.status_code == 400


def test_settings_pick_the_provider():
    assert isinstance(llm.chat_model(Settings()), llm.RuleBasedChatModel)
