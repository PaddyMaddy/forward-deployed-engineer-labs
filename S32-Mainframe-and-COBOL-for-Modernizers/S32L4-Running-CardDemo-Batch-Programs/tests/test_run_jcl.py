"""JCL-to-environment mapping and the data checks, without GnuCOBOL (fixtures are our own samples)."""
from decimal import Decimal
from pathlib import Path

from run_jcl import parms, plan

FX = Path(__file__).resolve().parent / "fixtures"
MAP = {"PM.ORDERS.DAILY": "work/orders.ps", "PM.ORDERS.POSTED": "work/posted.ps"}


def test_plan_maps_dd_to_files_and_reads_parm():
    p = plan(FX / "PMNIGHT.jcl", MAP)
    assert p == [{"step": "STEP10", "program": "PMORD01B", "parm": "2026113000",
                  "env": {"DD_ORDIN": "work/orders.ps", "DD_ORDOUT": "work/posted.ps"}, "missing": []}]


def test_missing_dataset_is_reported():
    p = plan(FX / "PMNIGHT.jcl", {"PM.ORDERS.DAILY": "x"})
    assert p[0]["missing"] == ["ORDOUT=PM.ORDERS.POSTED"]


def test_cobol_sign_overpunch_used_by_carddemo():
    from archaeology.copybook import zoned
    assert zoned("0000005047G", 2) == Decimal("504.77") and zoned("0000009190}", 2) == Decimal("-919.00")
