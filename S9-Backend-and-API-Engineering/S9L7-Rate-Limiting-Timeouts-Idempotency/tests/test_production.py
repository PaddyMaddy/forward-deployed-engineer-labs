import httpx
import pytest
from fastapi.testclient import TestClient

from app import kb_service, main, redis_client

TICKET = {"title": "VPN drops every 10 minutes", "requester": "paddy@paddymaddy.com"}


@pytest.fixture
def client(monkeypatch):
    redis_client.reset()
    main.TICKETS.clear()
    kb_service.state.update(fail_next=0, delay_s=0.0, calls=0)
    monkeypatch.setenv("KB_DEADLINE_S", "1")
    kb = httpx.AsyncClient(transport=httpx.ASGITransport(app=kb_service.app), base_url="http://kb", timeout=httpx.Timeout(0.5))
    main.app.dependency_overrides[main.get_http] = lambda: kb
    with TestClient(main.app) as c:
        yield c
    main.app.dependency_overrides.clear()


def test_idempotent_create(client):
    h = {"Idempotency-Key": "c8a1f0e2-retry-1"}
    first = client.post("/v1/tickets", json=TICKET, headers=h)
    again = client.post("/v1/tickets", json=TICKET, headers=h)
    assert first.status_code == again.status_code == 201 and first.json() == again.json()
    assert again.headers["idempotent-replayed"] == "true" and len(main.TICKETS) == 1
    other = client.post("/v1/tickets", json={**TICKET, "title": "Something else entirely"}, headers=h)
    assert other.status_code == 422
    assert client.post("/v1/tickets", json=TICKET).status_code == 422                 # header required
    assert client.post("/v1/tickets", json=TICKET, headers={"Idempotency-Key": "short"}).status_code == 400


def test_rate_limit(client):
    codes = [client.post("/v1/tickets", json=TICKET, headers={"Idempotency-Key": f"key-{i:04d}-abc"}) for i in range(6)]
    assert [c.status_code for c in codes] == [201] * 5 + [429]
    assert codes[4].headers["ratelimit-remaining"] == "0"
    assert 1 <= int(codes[5].headers["retry-after"]) <= 61


def test_cache_and_invalidation(client):
    a = client.get("/v1/kb/search?q=vpn")
    b = client.get("/v1/kb/search?q=VPN ")
    assert (a.headers["x-cache"], b.headers["x-cache"]) == ("MISS", "HIT") and kb_service.state["calls"] == 1
    assert client.post("/v1/kb/articles-changed").status_code == 204
    assert client.get("/v1/kb/search?q=vpn").headers["x-cache"] == "MISS" and kb_service.state["calls"] == 2


def test_retries_recover_from_two_503s(client):
    kb_service.state["fail_next"] = 2
    r = client.get("/v1/kb/search?q=payroll")
    assert r.status_code == 200 and r.json()["results"][0]["id"] == 2 and kb_service.state["calls"] == 3


def test_gives_up_with_502_after_three_failures(client):
    kb_service.state["fail_next"] = 5
    assert client.get("/v1/kb/search?q=laptop").status_code == 502


def test_slow_upstream_hits_the_deadline(client):
    kb_service.state["delay_s"] = 3.0
    r = client.get("/v1/kb/search?q=battery")
    assert r.status_code == 504 and r.json()["detail"] == "Knowledge base did not answer in time"
