from fastapi.testclient import TestClient

from service.api import app

c = TestClient(app)


def test_account_and_preview_explain_the_interest():
    assert c.get("/accounts/101").json()["curr_bal"] == "1520.40"
    p = c.get("/accounts/101/interest-preview").json()
    assert p["total_interest"] == "25.48" and p["lines"][0]["interest"] == "19.53"
    assert c.get("/accounts/105/interest-preview").json()["lines"][0]["rate_group"] == "DEFAULT"
    assert c.get("/accounts/104/interest-preview").json()["lines"][0]["rule"].startswith("BR-3")
    assert c.get("/accounts/999").status_code == 404
