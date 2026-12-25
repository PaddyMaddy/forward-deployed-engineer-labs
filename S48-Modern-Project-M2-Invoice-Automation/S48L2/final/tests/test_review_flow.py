"""Review flow against the mock SAP OData services (in-process, no network)."""
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.api import create_app
from app.sap_client import SapClient
from app.store import Queue
from sap_mock import mock_sap

ROOT = Path(__file__).resolve().parents[1]
INV = ROOT / "data" / "invoices"
R = {"X-Reviewer": "maddy@paddymaddy.com"}


def sap_client() -> TestClient:
    """An httpx-compatible client wired straight to the mock SAP app, with basic auth like the real one."""
    tc = TestClient(mock_sap.app, base_url="http://sap.local")
    tc.auth = ("ap.bot", "change-me-locally")
    return tc


@pytest.fixture()
def api(tmp_path):
    mock_sap.reset()
    app = create_app(sap=SapClient(sap_client()), queue=Queue(), inbox=tmp_path)
    with TestClient(app) as c:
        yield c


def upload(c, name):
    with open(INV / name, "rb") as fh:
        return c.post("/invoices", files={"file": (name, fh, "application/pdf")}).json()


def test_clean_invoice_posts_touchless(api):
    r = upload(api, "INV-2026-0418.pdf")
    assert r["status"] == "posted" and r["sap_document"] == "5105600101/2026" and r["reviewer"] == "touchless"


def test_duplicate_is_refused_by_sap(api):
    upload(api, "INV-2026-0418.pdf")
    r = upload(api, "INV-2026-0418.pdf")
    assert r["status"] == "review" and "M8/108" in r["note"]          # touchless gave up, a human sees why
    resp = api.post(f"/invoices/{r['id']}/approve", headers=R)
    assert resp.status_code == 502 and resp.json()["detail"]["code"] == "M8/108"


def test_scan_reviewed_corrected_and_posted(api):
    r = upload(api, "SCAN-0420.pdf")
    assert r["status"] == "review"
    detail = api.get(f"/invoices/{r['id']}").json()
    low = {k for k, v in detail["result"]["extraction"]["fields"].items() if 0 < v["confidence"] < 0.9}
    assert low == {"po_number", "total", "supplier_ein"}
    assert detail["sap"]["supplier"]["Supplier"] == "100045" and detail["match_issues"] == []
    fixed = api.put(f"/invoices/{r['id']}/fields", headers=R,
                    json={"fields": {"po_number": "4500000124", "total": "1688.70", "supplier_ein": "84-2718465"}}).json()
    assert fixed["result"]["decision"] == "auto" and fixed["result"]["extraction"]["fields"]["total"]["source"] == "human:maddy@paddymaddy.com"
    done = api.post(f"/invoices/{r['id']}/approve", headers=R).json()
    assert done["status"] == "posted" and done["sap_document"].endswith("/2026") and done["reviewer"] == "maddy@paddymaddy.com"


def test_errors_block_approval_until_fixed(api):
    r = upload(api, "INV-2026-0419.pdf")
    resp = api.post(f"/invoices/{r['id']}/approve", headers=R)
    assert resp.status_code == 409 and resp.json()["detail"]["issues"][0]["code"] == "TOTAL_MISMATCH"
    api.put(f"/invoices/{r['id']}/fields", headers=R, json={"fields": {"total": "562.90"}})
    assert api.post(f"/invoices/{r['id']}/approve", headers=R).json()["status"] == "posted"


def test_non_po_invoice_is_rejected_to_another_flow(api):
    r = upload(api, "BC-77812.pdf")
    assert api.post(f"/invoices/{r['id']}/approve", headers=R).status_code == 409
    out = api.post(f"/invoices/{r['id']}/reject", headers=R, json={"reason": "non-PO: send to the cost-center approver"}).json()
    assert out["status"] == "rejected" and api.get("/invoices", params={"status": "rejected"}).json()[0]["file"] == "BC-77812.pdf"


def test_sap_needs_csrf_token():
    mock_sap.reset()
    c = sap_client()
    r = c.post("/sap/opu/odata/sap/API_SUPPLIERINVOICE_PROCESS_SRV/A_SupplierInvoice", json={})
    assert r.status_code == 403 and r.headers["x-csrf-token"] == "Required"
    assert TestClient(mock_sap.app).get("/sap/opu/odata/sap/API_BUSINESS_PARTNER/A_Supplier").status_code == 401
