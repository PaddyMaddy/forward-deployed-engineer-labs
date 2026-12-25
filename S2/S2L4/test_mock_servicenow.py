"""Tests: the mock answers like the parts of the real Table API the course uses."""
import base64

import pytest
from fastapi.testclient import TestClient

import mock_servicenow as sn

AUTH = {"Authorization": "Basic " + base64.b64encode(b"paddy.admin:change-me-locally").decode()}


@pytest.fixture(autouse=True)
def fresh():
    sn.reset()
    yield


client = TestClient(sn.app)


def test_needs_basic_auth():
    r = client.get("/api/now/table/incident")
    assert r.status_code == 401 and r.json()["status"] == "failure"


def test_list_with_query_limit_and_fields():
    r = client.get("/api/now/table/incident", headers=AUTH,
                   params={"sysparm_query": "active!=false^priority=2^ORDERBYnumber", "sysparm_limit": 1,
                           "sysparm_fields": "number,short_description"})
    assert r.status_code == 200
    assert r.headers["X-Total-Count"] == "2"
    assert r.json()["result"] == [{"number": "INC0010001", "short_description": "Payroll export job failed overnight"}]


def test_create_update_get_delete():
    r = client.post("/api/now/table/incident", headers=AUTH,
                    json={"short_description": "Printer offline on floor 3", "caller_id": "maddy"})
    assert r.status_code == 201
    rec = r.json()["result"]
    assert rec["number"] == "INC0010106" and rec["state"] == "1" and len(rec["sys_id"]) == 32
    u = client.patch(f"/api/now/table/incident/{rec['sys_id']}", headers=AUTH, json={"state": "2", "work_notes": "Checked toner"})
    assert u.json()["result"]["state"] == "2" and "Checked toner" in u.json()["result"]["work_notes"]
    assert client.get(f"/api/now/table/incident/{rec['sys_id']}", headers=AUTH).status_code == 200
    assert client.delete(f"/api/now/table/incident/{rec['sys_id']}", headers=AUTH).status_code == 204
    assert client.get(f"/api/now/table/incident/{rec['sys_id']}", headers=AUTH).status_code == 404


def test_like_query_on_knowledge():
    r = client.get("/api/now/table/kb_knowledge", headers=AUTH, params={"sysparm_query": "short_descriptionLIKEvpn"})
    assert [x["number"] for x in r.json()["result"]] == ["KB0010001"]
