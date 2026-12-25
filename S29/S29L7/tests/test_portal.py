import pytest
from fastapi.testclient import TestClient

import portal_demo as d
from portal.main import app


@pytest.fixture(scope="module")
def ctx(tmp_path_factory):
    import os
    os.environ["AUDIT_FILE"] = str(tmp_path_factory.mktemp("audit") / "a.jsonl")
    iss, srv = d.start()
    with TestClient(app) as c:
        yield iss, c
    srv.shutdown()


def h(tok):
    return {"Authorization": f"Bearer {tok}"}


def test_finance_user_gets_finance_doc_of_own_tenant_only(ctx):
    iss, c = ctx
    r = c.post("/ask", json={"question": "payroll export"}, headers=h(d.token(iss, "paddy", scp="Portal.Ask", groups=["finance"])))
    assert r.json()["sources"] == ["PM-FIN-102"]


def test_support_user_does_not_get_finance_doc(ctx):
    iss, c = ctx
    r = c.post("/ask", json={"question": "payroll export"}, headers=h(d.token(iss, "maddy", scp="Portal.Ask", groups=["support"])))
    assert "PM-FIN-102" not in r.json()["sources"]


def test_other_tenant_isolated(ctx):
    iss, c = ctx
    tok = d.token(iss, "acme.user", d.ACME_TID, scp="Portal.Ask", roles=["Portal.Agent"], groups=["finance"])
    assert c.post("/ask", json={"question": "payroll export"}, headers=h(tok)).json()["sources"] == ["ACME-FIN-502"]
    assert [t["id"] for t in c.get("/tickets", headers=h(tok)).json()] == [3]


def test_tenant_not_onboarded(ctx):
    iss, c = ctx
    r = c.post("/ask", json={"question": "payroll"}, headers=h(d.token(iss, "x", d.STRANGER_TID, scp="Portal.Ask")))
    assert r.status_code == 401 and r.json()["detail"] == "tenant not onboarded"


def test_roles(ctx):
    iss, c = ctx
    assert c.get("/tickets", headers=h(d.token(iss, "maddy", scp="Portal.Ask"))).status_code == 403
    assert c.get("/admin/audit", headers=h(d.token(iss, "paddy", roles=["Portal.Admin"]))).json()["chain_ok"] is True


def test_service_account_key(ctx):
    _, c = ctx
    raw = app.state.keys.issue("reporting-job")
    assert c.get("/reports/counts", headers={"X-API-Key": raw}).json() == {"acme-sample": 1, "paddymaddy": 2}
    assert c.get("/reports/counts", headers={"X-API-Key": raw + "x"}).status_code == 401
