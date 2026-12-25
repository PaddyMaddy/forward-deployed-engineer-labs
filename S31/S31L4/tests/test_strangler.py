"""Gateway routing decisions, the ACL mapping, and the whole path through the gateway (upstreams in-process)."""
from decimal import Decimal

import httpx
import pytest
from fastapi.testclient import TestClient

import gateway
import invoice_service
import legacy_monolith
from acl import to_customer, to_invoice


@pytest.fixture
def gw():
    clients = {"legacy": httpx.AsyncClient(transport=httpx.ASGITransport(app=legacy_monolith.app), base_url="http://legacy"),
               "invoices": httpx.AsyncClient(transport=httpx.ASGITransport(app=invoice_service.app), base_url="http://invoices")}
    gateway.app.state.clients = clients            # upstreams in-process instead of real ports
    return TestClient(gateway.app)


def test_acl_maps_legacy_records():
    inv = to_invoice(legacy_monolith.INVOICES[1])
    assert (inv.net, inv.tax, inv.gross, inv.status, str(inv.due)) == (Decimal("18700.50"), Decimal("3366.09"), Decimal("22066.59"), "open", "2026-12-05")
    assert to_customer(legacy_monolith.CUSTOMERS["1000100"]).name == "PaddyMaddy Retail (sample)"


def test_allow_listed_user_goes_to_new_service(gw):
    r = gw.get("/api/invoices", params={"customer": "1000100"}, headers={"X-User": "paddy"})
    assert r.headers["X-Served-By"] == "invoices" and r.json()["SOURCE"] == "invoice-service"


def test_everyone_else_stays_on_legacy(gw):
    r = gw.get("/api/invoices", params={"customer": "1000100"}, headers={"X-User": "maddy"})
    assert r.headers["X-Served-By"] == "legacy" and r.json()["SOURCE"] == "monolith"


def test_same_payload_both_sides(gw):
    a = gw.get("/api/invoices", params={"customer": "1000101"}, headers={"X-User": "paddy"}).json()
    b = gw.get("/api/invoices", params={"customer": "1000101"}, headers={"X-User": "maddy"}).json()
    assert a["ROWS"] == b["ROWS"]


def test_percentage_is_stable_per_user():
    cfg = {"routes": [{"prefix": "/api/invoices", "to": "invoices", "flag": "f"}], "flags": {"f": {"enabled": True, "percent": 25}}}
    users = [f"user{i}" for i in range(1000)]
    first = [gateway.choose(cfg, "/api/invoices", u) for u in users]
    assert first == [gateway.choose(cfg, "/api/invoices", u) for u in users]
    assert 200 < first.count("invoices") < 300


def test_unflagged_routes_and_kill_switch(gw):
    assert gw.get("/api/customers/1000100").headers["X-Served-By"] == "legacy"
    gateway.app.state.cfg["flags"]["invoices-new-service"]["enabled"] = False
    try:
        assert gw.get("/api/invoices", params={"customer": "1000100"}, headers={"X-User": "paddy"}).headers["X-Served-By"] == "legacy"
    finally:
        gateway.app.state.cfg["flags"]["invoices-new-service"]["enabled"] = True
