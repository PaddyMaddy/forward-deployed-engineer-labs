"""Discovery tools on a tiny fixture application (no download needed)."""
from pathlib import Path

from tools.quick_scan import scan

FIX = Path(__file__).parent / "fixtures" / "mini-app"


def test_quick_scan_counts_kinds():
    rows = {k: (n, l) for k, n, l in scan(FIX)}
    assert rows["COBOL program"][0] == 2 and rows["JCL job"] == (1, 3)
