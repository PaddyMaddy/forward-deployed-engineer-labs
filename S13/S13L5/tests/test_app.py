from fastapi.testclient import TestClient

from app.main import app

c = TestClient(app)
TEXT = "Intro.\n\nThe VPN profile expired on Sunday. Users were disconnected every few minutes. A new profile fixed it."


def test_health_reports_version():
    assert c.get("/health").json() == {"status": "ok", "version": "1.0.0"}


def test_summarize_longest_paragraph():
    r = c.post("/summarize", json={"text": TEXT, "sentences": 2}).json()
    assert r == {"summary": "The VPN profile expired on Sunday. Users were disconnected every few minutes.", "chars_in": len(TEXT)}


def test_validation():
    assert c.post("/summarize", json={"text": "too short"}).status_code == 422
