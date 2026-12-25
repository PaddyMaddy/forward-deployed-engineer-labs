import json
from datetime import date
from decimal import Decimal
from pathlib import Path

import httpx

from app.extractors.docai import AzureDocumentIntelligence, FixtureDocumentAI, parse_analyze_result
from app.extractors.pdf_text import PdfTextExtractor
from app.pipeline import process
from app.validate import ein_ok, validate

ROOT = Path(__file__).resolve().parents[1]
INV = ROOT / "data" / "invoices"
DOCAI = FixtureDocumentAI(ROOT / "data" / "docai")


def test_layout_extraction_reads_fields_and_table():
    ex = PdfTextExtractor().extract(INV / "INV-2026-0418.pdf")
    v = {k: f.value for k, f in ex.fields.items()}
    assert v["invoice_id"] == "INV-2026-0418" and v["po_number"] == "4500000123" and v["supplier_ein"] == "84-2718465"
    assert v["supplier_name"] == "Summit Office Supplies (sample)" and v["total"] == "2446.45"
    assert [(i.description, i.quantity, i.amount) for i in ex.items] == [
        ("Letter copy paper, case of 10 reams", Decimal("40"), Decimal("2080.00")), ("Whiteboard markers, box of 10", Decimal("12"), Decimal("180.00"))]


def test_clean_invoice_is_auto_routed():
    r = process(INV / "INV-2026-0418.pdf", DOCAI)
    assert r.decision == "auto" and r.issues == [] and r.invoice.total == Decimal("2446.45")


def test_wrong_total_goes_to_review():
    r = process(INV / "INV-2026-0419.pdf", DOCAI)
    assert r.decision == "review" and [i.code for i in r.issues] == ["TOTAL_MISMATCH"]


def test_missing_po_is_a_warning_for_review():
    r = process(INV / "BC-77812.pdf", DOCAI)
    assert r.decision == "review" and [(i.code, i.severity) for i in r.issues] == [("NO_PO", "warning")]


def test_scan_uses_document_ai_and_low_confidence_needs_a_human():
    assert PdfTextExtractor().extract(INV / "SCAN-0420.pdf") is None
    r = process(INV / "SCAN-0420.pdf", DOCAI)
    assert r.extraction.method == "document-ai" and r.decision == "review"
    assert {i.field for i in r.issues if i.code == "LOW_CONFIDENCE"} == {"po_number", "total", "supplier_ein"}
    assert r.min_confidence == 0.62


def test_ein_format_and_prefix():
    assert ein_ok("84-2718465") and not ein_ok("07-2718465") and not ein_ok("842718465") and not ein_ok("84-271846")


def test_future_date_and_bad_ein(tmp_path):
    ex = PdfTextExtractor().extract(INV / "INV-2026-0418.pdf")
    ex.fields["supplier_ein"].value = "07-2718465"
    r = validate(ex, today=date(2026, 11, 1))
    assert {i.code for i in r.issues} == {"BAD_EIN", "FUTURE_DATE"}


def test_azure_client_polls_until_succeeded():
    fixture = json.loads((ROOT / "data" / "docai" / "SCAN-0420.analyze-result.json").read_text())
    calls = []

    def handler(req: httpx.Request):
        calls.append((req.method, req.url.path))
        if req.method == "POST":
            assert req.headers["Ocp-Apim-Subscription-Key"] == "test-key" and "api-version=2024-11-30" in str(req.url)
            return httpx.Response(202, headers={"Operation-Location": "https://docai.example.com/documentintelligence/documentModels/prebuilt-invoice/analyzeResults/1"})
        return httpx.Response(200, json={"status": "running"} if len(calls) < 3 else fixture)

    client = AzureDocumentIntelligence("https://docai.example.com", "test-key", http=httpx.Client(transport=httpx.MockTransport(handler)), poll_seconds=0)
    ex = client.extract(INV / "SCAN-0420.pdf")
    assert [m for m, _ in calls] == ["POST", "GET", "GET"] and ex.fields["total"].confidence == 0.62
    assert parse_analyze_result(fixture, "x.pdf").items[0].quantity == Decimal("30")
