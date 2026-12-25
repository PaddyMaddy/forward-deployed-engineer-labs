"""Archaeology tools on a small sample program (our own, no download needed)."""
from pathlib import Path

from archaeology.cobol_scan import resolve, scan_program
from archaeology.rules import candidates
from archaeology.verify_docs import check

HERE = Path(__file__).resolve().parent / "fixtures"


def test_scan_sample_program():
    p = scan_program(HERE / "PMPAY01C.cbl", [HERE])
    assert p.name == "PMPAY01C" and p.kind == "cics"
    assert p.copybooks == ["PMPAYREC"] and "1000-CHECK-LIMIT" in p.paragraphs
    resolve({"PMPAY01C": p, "PMMENU0C": p.__class__("PMMENU0C", "x"), "PMAUDT0C": p.__class__("PMAUDT0C", "y")})
    targets = {(c["to"], c["resolved_by"]) for c in p.calls}
    assert ("PMAUDT0C", "literal") in targets and ("PMMENU0C", "MOVE/VALUE") in targets
    assert {f["name"] for f in p.files} == {"PAYFILE"}


def test_rule_candidates_have_evidence():
    rules = candidates(HERE / "PMPAY01C.cbl")
    assert any(r["message"] == "PAYMENT ABOVE DAILY LIMIT" and r["evidence"].startswith("PMPAY01C.cbl:") for r in rules)


def test_verify_catches_unsupported_claim(tmp_path):
    md = tmp_path / "d.md"
    md.write_text("- Rejects with 'PAYMENT ABOVE DAILY LIMIT' when `PAY-AMOUNT` is above `WS-DAILY-LIMIT` [PMPAY01C.cbl:30-34]\n"
                  "- Sends an email to the customer 'EMAIL SENT' [PMPAY01C.cbl:30-34]\n- Is very old\n")
    status = [s for s, _ in check(md, HERE)]
    assert status == ["VERIFIED", "UNSUPPORTED", "NO-CITATION"]
