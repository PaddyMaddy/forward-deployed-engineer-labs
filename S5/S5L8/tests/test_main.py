from fastapi.testclient import TestClient

from ticket_summary import __version__
from ticket_summary.main import app

c = TestClient(app)
T = [
    {"number": "INC0010001", "priority": 1, "queue": "network"},
    {"number": "INC0010002", "priority": 3, "queue": "network"},
    {"number": "INC0010003", "priority": 1, "queue": "access", "open": False},
    {"number": "INC0010004", "priority": 2, "queue": "hardware"},
]


def test_health_shows_version():
    assert c.get("/health").json() == {"status": "ok", "version": __version__}


def test_summary_counts_open_only():
    s = c.post("/summary", json=T).json()
    assert s == {
        "total": 4,
        "open": 3,
        "by_priority": {"P1": 1, "P2": 1, "P3": 1},
        "by_queue": {"network": 2, "hardware": 1},
        "oldest_critical": "INC0010001",
    }


def test_bad_ticket_number_is_422():
    r = c.post("/summary", json=[{"number": "REQ1", "priority": 1, "queue": "x"}])
    assert r.status_code == 422


def test_empty_list():
    assert c.post("/summary", json=[]).json()["oldest_critical"] is None
