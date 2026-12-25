from assistant.evals import run
from assistant.try_sso import client, token


def test_evals_all_pass():
    passed, total = run()
    assert passed == total


def test_sign_in_and_roles():
    c = client()
    q = {"q": "Which is the cheapest mug?"}
    assert c.get("/ask", params=q).status_code == 401
    r = c.get("/ask", params=q, headers={"Authorization": f"Bearer {token(['Catalog.Reader'])}"})
    assert r.status_code == 200 and r.json()["items"] == [1]
    assert c.post("/items/5/draft", headers={"Authorization": f"Bearer {token(['Catalog.Reader'])}"}).status_code == 403
    d = c.post("/items/5/draft", headers={"Authorization": f"Bearer {token(['Catalog.Editor'])}"}).json()
    assert d["status"] == "needs human review" and d["unsupported_claims"] == [] and "59.00" in d["draft"]
    assert c.get("/ask", params=q, headers={"Authorization": f"Bearer {token(['Catalog.Reader'], aud='api://other-app')}"}).status_code == 401
    assert c.get("/ask", params=q, headers={"Authorization": f"Bearer {token(['Catalog.Reader'], exp_in=-60)}"}).status_code == 401
