from fastapi.testclient import TestClient

from backend import main

c = TestClient(main.app)


def setup_function():
    main.reset()


def test_list_sorted_by_priority_then_age():
    numbers = [t["number"] for t in c.get("/api/tickets").json()]
    assert numbers[:2] == ["INC0010004", "INC0010006"] and len(numbers) == 6


def test_filters():
    assert [t["number"] for t in c.get("/api/tickets", params={"q": "vpn"}).json()] == ["INC0010002"]
    assert {t["priority"] for t in c.get("/api/tickets", params={"priority": 2}).json()} == {2}


def test_create_validates_and_numbers():
    bad = c.post("/api/tickets", json={"title": "x", "priority": 9, "queue": "Network", "caller": "nope"})
    assert bad.status_code == 422 and {e["loc"][-1] for e in bad.json()["detail"]} == {"title", "priority", "caller"}
    ok = c.post("/api/tickets", json={"title": "Printer offline on floor 3", "priority": 3, "queue": "Hardware", "caller": "maddy@paddymaddy.com"})
    assert ok.status_code == 201 and ok.json()["number"] == "INC0010107" and ok.json()["status"] == "new"


def test_404_and_patch():
    assert c.get("/api/tickets/INC9999999").status_code == 404
    assert c.patch("/api/tickets/INC0010002", json={"assignee": "Paddy", "status": "in_progress"}).json()["assignee"] == "Paddy"
