import base64

import pytest
from fastapi.testclient import TestClient

from app import main


@pytest.fixture
def client():
    main.store.__init__()                       # fresh store per test
    return TestClient(main.app)


def new(client, **kw):
    body = {"title": "VPN drops every 10 minutes", "requester": "paddy@paddymaddy.com", "priority": "P2", **kw}
    return client.post("/v1/tickets", json=body)


def test_create_returns_201_and_location(client):
    r = new(client)
    assert r.status_code == 201 and r.headers["location"] == "/v1/tickets/1001"
    assert r.json()["status"] == "open"


def test_validation_errors_are_422(client):
    assert new(client, title="VPN").status_code == 422                      # too short
    assert new(client, requester="not-an-email").status_code == 422
    assert new(client, priority="P9").status_code == 422
    assert new(client, colour="red").status_code == 422                     # extra field forbidden


def test_get_list_patch_put_delete(client):
    tid = new(client).json()["id"]
    new(client, title="Laptop battery swelling", priority="P1")
    assert client.get(f"/v1/tickets/{tid}").status_code == 200
    page = client.get("/v1/tickets?limit=1&offset=1").json()
    assert page["total"] == 2 and page["items"][0]["title"] == "Laptop battery swelling"
    p = client.patch(f"/v1/tickets/{tid}", json={"status": "in_progress"}).json()
    assert p["status"] == "in_progress" and p["priority"] == "P2"            # untouched fields stay
    full = {"title": "VPN fixed by new profile", "requester": "maddy@paddymaddy.com", "priority": "P3", "status": "resolved"}
    assert client.put(f"/v1/tickets/{tid}", json=full).status_code == 422    # PUT needs every field, also the description
    full["description"] = None
    assert client.put(f"/v1/tickets/{tid}", json=full).json()["requester"] == "maddy@paddymaddy.com"
    assert client.get("/v1/tickets?status=resolved").json()["total"] == 1
    assert client.delete(f"/v1/tickets/{tid}").status_code == 204
    r = client.get(f"/v1/tickets/{tid}")
    assert r.status_code == 404 and r.headers["content-type"] == "application/problem+json"
    assert client.delete(f"/v1/tickets/{tid}").status_code == 404


def test_v2_shape(client):
    tid = new(client).json()["id"]
    body = client.get(f"/v2/tickets/{tid}").json()
    assert "summary" in body and "title" not in body and body["links"]["v1"] == f"/v1/tickets/{tid}"


def test_basic_auth(client):
    assert client.get("/v1/admin/stats").status_code == 401
    bad = base64.b64encode(b"paddy:wrong").decode()
    assert client.get("/v1/admin/stats", headers={"Authorization": f"Basic {bad}"}).status_code == 401
    assert client.get("/v1/admin/stats", auth=("paddy", "change me now")).json() == {"tickets": 0, "asked_by": "paddy"}


def test_openapi_documents_everything(client):
    spec = client.get("/openapi.json").json()
    assert spec["info"]["version"] == "2.0.0"
    assert set(spec["paths"]) == {"/v1/tickets", "/v1/tickets/{ticket_id}", "/v2/tickets/{ticket_id}", "/v1/admin/stats"}
    assert "404" in spec["paths"]["/v1/tickets/{ticket_id}"]["get"]["responses"]
    assert client.get("/docs").status_code == 200
