import sys
from pathlib import Path

import openpyxl

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE / "tools"))
import uat_report  # noqa: E402
import uat_workbook  # noqa: E402


def test_cycle1_is_no_go():
    r = uat_report.report(HERE / "uat", 1, "2027-03-05")
    assert r["counts"] == {"Pass": 11, "Fail": 7, "Blocked": 1, "Not run": 1}
    assert r["open"]["S1"] == ["DEF-01"] and len(r["open"]["S2"]) == 3
    assert r["go"] is False and r["p1_fail"] == ["UAT-03", "UAT-06", "UAT-07", "UAT-13", "UAT-16"]


def test_cycle2_is_go():
    r = uat_report.report(HERE / "uat", 2, "2027-03-12")
    assert r["counts"] == {"Pass": 19, "Fail": 1} and r["pass_rate"] == 95.0
    assert r["open"] == {"S1": [], "S2": [], "S3": ["DEF-06"], "S4": ["DEF-07"]}
    assert r["go"] is True


def test_workbook_has_dropdowns_formulas_and_colors(tmp_path):
    wb = openpyxl.load_workbook(uat_workbook.build(HERE / "uat", tmp_path / "w.xlsx"))
    assert wb.sheetnames == ["Summary", "Scenarios", "Cycle 1", "Cycle 2", "Defects"]
    assert wb["Summary"]["B2"].value == "=COUNTIF('Cycle 1'!D:D,\"Pass\")"
    assert any('"Pass,Fail,Blocked,Not run"' in dv.formula1 for dv in wb["Cycle 1"].data_validations.dataValidation)
    assert len(wb["Cycle 2"].conditional_formatting) == 1 and wb["Defects"].max_row == 8
