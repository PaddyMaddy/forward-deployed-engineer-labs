"""RBAC rules in the API (always runs: a fake repository records what the database would be asked)."""
import pytest
from fastapi.testclient import TestClient

from app.main import app


class FakeRepo:
    def __init__(self):
        self.calls = []

    def list_tickets(self, tenant, role):
        self.calls.append(("list", tenant, role))
        return [{"id": 1, "tenant_id": tenant, "title": "t", "sensitivity": "internal", "status": "open"}]

    def close_ticket(self, tenant, role, ticket_id):
        self.calls.append(("close", tenant, role, ticket_id))
        return 0 if ticket_id == 4 else 1


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setenv("DEV_AUTH", "1")
    app.state.repo = FakeRepo()
    return TestClient(app)


def h(user):
    return {"X-Dev-User": user}


def test_unauthenticated(client):
    assert client.get("/tickets").status_code == 401


def test_tenant_and_role_go_to_the_database(client):
    client.get("/tickets", headers=h("acme.user"))
    assert app.state.repo.calls[-1] == ("list", "acme-sample", "agent")


@pytest.mark.parametrize("user, status", [("guest", 403), ("maddy", 200), ("paddy", 200)])
def test_close_needs_permission(client, user, status):
    assert client.post("/tickets/1/close", headers=h(user)).status_code == status


def test_other_tenant_ticket_looks_missing(client):
    assert client.post("/tickets/4/close", headers=h("maddy")).status_code == 404


def test_dev_header_off_by_default(monkeypatch):
    monkeypatch.delenv("DEV_AUTH", raising=False)
    assert TestClient(app).get("/tickets", headers=h("paddy")).status_code == 401
