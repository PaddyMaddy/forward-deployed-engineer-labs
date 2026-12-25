import json

from annotate import annotate
from ocr_pipeline import extract
from review import review

CLEAN, SCAN = "data/images/invoice_pm-inv-2041.png", "data/images/invoice_pm-inv-2041_scan.png"
# What the invoice really says: the reviewer reads these off the paper. OCR of the scan differs by Tesseract version and font.
TRUTH = {"invoice_number": "PM-INV-2041", "invoice_date": "11/18/2026", "po_number": "PO-2026-0007",
         "subtotal": "8,440.00", "tax": "696.30", "total": "9,136.30"}


def test_clean_invoice_is_auto_approved_with_a_checked_table():
    r = extract(CLEAN)
    f = {x["name"]: x["value"] for x in r["fields"]}
    assert r["status"] == "auto-approved" and f["total"] == "9,136.30" and f["invoice_number"] == "PM-INV-2041"
    assert [row["Amount"][0] for row in r["table"]] == ["6,400.00", "1,520.00", "520.00"]
    assert all(row["check"] == "ok" for row in r["table"])
    assert all(x["box"] and x["conf"] >= 0.8 for x in r["fields"])


def test_poor_scan_goes_to_review():
    r = extract(SCAN)
    assert r["status"] == "needs review" and r["mean_conf"] < 0.8
    assert r["review"] and all(x["reason"] for x in r["review"])


def test_reviewer_corrections_close_the_case(tmp_path, monkeypatch):
    res = extract(SCAN)
    p = tmp_path / "scan.json"
    p.write_text(json.dumps(res))
    monkeypatch.chdir(tmp_path)
    (tmp_path / "out").mkdir()
    fixes = {x["name"]: TRUTH[x["name"]] for x in res["review"]}      # the reviewer corrects every flagged field
    d = review(str(p), fixes, "Maddy")
    assert d["status"] == "approved" and d["reviewed_by"] == "Maddy"
    assert review(str(p), {**fixes, "tax": "690.00"}, "Maddy")["status"] == "still open"
    assert review(str(p), {**fixes, "total": "9.136.30"}, "Maddy")["status"] == "still open"   # a misread number never crashes


def test_annotation_image_is_written():
    out = annotate(SCAN)
    assert out.exists() and out.stat().st_size > 1000
