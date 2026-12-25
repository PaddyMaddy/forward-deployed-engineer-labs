from fastapi.testclient import TestClient

from claims_api.app import create_app
from claims_api.auth import Actor

RETAIL = lambda: Actor(user="maddy@paddymaddy.com", tenant="pm-retail", roles=["Claims.Adjuster"])  # noqa: E731
PARTNERS = lambda: Actor(user="maddy@paddymaddy.com", tenant="pm-partners", roles=["Claims.Adjuster"])  # noqa: E731


def test_fast_track_claim_is_approved_and_paid(wired):
    with TestClient(create_app(actor=RETAIL)) as c:
        claim = c.post("/claims/intake", json={"pack": "CP-001"}).json()
        assert claim["route"] == "fast_track" and claim["payable"] == 1550 and claim["holder"] == "Paddy"
        out = c.post(f"/claims/{claim['id']}/decision", json={"action": "approve", "reason": "photos and estimate match"}).json()
        assert out["status"] == "paid" and out["payment_doc"] == "1900000001"
        assert out["decisions"][0]["by"] == "maddy@paddymaddy.com" and out["decisions"][0]["reason"] == "photos and estimate match"


def test_siu_claim_opens_servicenow_ticket_and_cannot_be_paid(wired):
    with TestClient(create_app(actor=PARTNERS)) as c:
        claim = c.post("/claims/intake", json={"pack": "CP-003"}).json()
        assert claim["route"] == "siu" and claim["siu_ticket"].startswith("INC")
        inc = [r for r in wired.DB["incident"].values() if r["number"] == claim["siu_ticket"]][0]
        assert inc["assignment_group"] == "SIU" and "AUTO-4.1" in inc["description"]
        assert c.post(f"/claims/{claim['id']}/decision", json={"action": "approve", "reason": "x"}).status_code == 409


def test_adjuster_override_is_recorded(wired):
    with TestClient(create_app(actor=RETAIL)) as c:
        claim = c.post("/claims/intake", json={"pack": "CP-002"}).json()
        out = c.post(f"/claims/{claim['id']}/decision", json={"action": "route", "route": "siu", "reason": "repeat repair shop seen in 3 claims"}).json()
        assert out["route"] == "siu" and out["decisions"][-1]["reason"] == "repeat repair shop seen in 3 claims"


def test_legacy_status_through_the_facade(wired):
    with TestClient(create_app(actor=RETAIL)) as c:
        claim = c.post("/claims/intake", json={"pack": "CP-001"}).json()
        st = c.get(f"/claims/{claim['id']}/legacy-status/MC-2026-000103").json()
        assert st["status"] == "payment_pending" and st["reserve_usd"] == 2800


def test_tenants_do_not_see_each_others_claims(wired):
    with TestClient(create_app(actor=RETAIL)) as c:
        c.post("/claims/intake", json={"pack": "CP-003"})          # tenant pm-partners
        assert c.get("/claims").json() == []                          # dev actor is tenant pm-retail
