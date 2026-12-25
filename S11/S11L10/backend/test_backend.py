import json

from fastapi.testclient import TestClient

from backend import chat, tickets
from backend.main import app

chat.DELAY = 0
c = TestClient(app)


def setup_function():
    tickets.reset()


def test_one_app_serves_tickets_and_chat():
    assert c.get("/api/health").json() == {"status": "ok", "tickets": 6}
    with c.stream("POST", "/api/chat", json={"question": "How do I reset my password?"}) as r:
        body = r.read().decode()
    assert "KB0010003" in body and body.rstrip().endswith('data: {"citations": [1]}')


def test_escalation_creates_a_ticket():
    t = c.post("/api/tickets", json={"title": "Assistant could not answer: cafeteria menu", "description": "Asked in the assistant",
                                     "priority": 4, "queue": "Inquiry", "caller": "paddy@paddymaddy.com"}).json()
    assert t["number"] == "INC0010107" and c.get("/api/health").json()["tickets"] == 7
