from pathlib import Path

import build_report

FX = Path(__file__).resolve().parent / "fixtures"


def test_report_without_code(tmp_path):
    md = build_report.build(None, tmp_path, "2026-11-30")
    assert "| APP-01 | Card Account Core (CardDemo)" in md and "**Refactor**" in md
    assert "retiring 3 applications saves USD 49,000 a year" in md
    assert (tmp_path / "portfolio_assessment.xlsx").exists()


def test_report_with_code_evidence(tmp_path):
    md = build_report.build(FX, tmp_path, "2026-11-30")
    assert "## Evidence: mainframe code base" in md and "| PMNIGHT | PMORD01B | ORDOUT | writes | PM.ORDERS.POSTED |" in md
