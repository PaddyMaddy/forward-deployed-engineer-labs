import sys
from decimal import Decimal as D
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE / "model"))
import estimate as est  # noqa: E402


def test_pert_and_critical_path():
    r = est.estimate(HERE / "model" / "estimate.csv", HERE / "model" / "day_rates.csv")
    t = r["tasks"]
    assert t["T07"]["e"].quantize(D("0.01")) == D("12.67")        # (8 + 4*12 + 20) / 6
    assert r["critical_path"] == CRITICAL
    assert t["T15"]["kind"] == "loe" and "T15" not in r["critical_path"]
    assert r["duration_days"] == DURATION and r["p80_days"] == P80


CRITICAL, DURATION, P80 = ["T01", "T03", "T08", "T10", "T11", "T12", "T13"], D("62.0"), D("64.0")
