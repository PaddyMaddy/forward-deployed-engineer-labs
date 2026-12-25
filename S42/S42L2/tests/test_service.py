from fastapi.testclient import TestClient

from app import Settings, create_app
from slo_calc import parse_prometheus, slis


def test_metrics_page_gives_the_sli():
    app = create_app(Settings(error_rate=0.2, large_ms=1, small_ms=1, seed=11))
    c = TestClient(app)
    codes = [c.post("/answer", json={"question": "How do I reset my VPN profile?"}).status_code for _ in range(50)]
    s = slis(parse_prometheus(c.get("/metrics").text))
    assert s["total"] == 50 and s["bad"] == codes.count(503) and 0 < s["bad"] < 25
    assert s["under_2s"] == 1.0
    assert c.get("/health").json()["release"] == "v42"


def test_answer_uses_the_knowledge_base():
    c = TestClient(create_app(Settings(large_ms=1)))
    body = c.post("/answer", json={"question": "password reset link expired"}).json()
    assert body["sources"][0] == "KB-105" and "30 minutes" in body["answer"]
