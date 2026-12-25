"""Discovery tools on a tiny fixture application (no download needed)."""
from pathlib import Path

from tools.inventory import inventory
from tools.quick_scan import scan

FIX = Path(__file__).parent / "fixtures" / "mini-app"


def test_quick_scan_counts_kinds():
    rows = {k: (n, l) for k, n, l in scan(FIX)}
    assert rows["COBOL program"][0] == 2 and rows["JCL job"] == (1, 3)


def test_inventory_finds_copybooks_calls_files_and_jobs():
    inv = inventory(FIX)
    p = inv["programs"]["PAYCALC"]
    assert p["copybooks"] == ["COMMON1", "PAYREC"] and p["calls"] == ["DATEUTIL"] and p["files"] == ["PAY-FILE->PAYFILE"]
    assert p["kind"] == "batch" and inv["programs"]["PAYSCRN"]["kind"] == "online (CICS)"
    assert inv["program_run_by"]["PAYCALC"] == ["PAYJOB.STEP10"]
    assert sorted(inv["copybook_used_by"]["COMMON1"]) == ["PAYCALC", "PAYSCRN"]
