from fastapi.testclient import TestClient

from main import app

c = TestClient(app)


def test_health():
    assert c.get("/health").json() == {"status": "ok"}


def test_whoami_echoes_proxy_headers(caplog):
    caplog.set_level("INFO", logger="uvicorn.error")
    r = c.get("/api/whoami", headers={"X-Forwarded-For": "203.0.113.7", "X-Real-IP": "203.0.113.7",
                                       "X-Forwarded-Proto": "http", "X-Request-ID": "abc123"})
    body = r.json()
    assert body["x_forwarded_for"] == "203.0.113.7" and body["x_request_id"] == "abc123"
    assert "request_id=abc123" in caplog.text
