import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "measure"))
import before_after  # noqa: E402
import run_pilot  # noqa: E402


def test_pilot_and_before_after(tmp_path):
    path = run_pilot.main(tmp_path / "pilot-audit.jsonl")
    out = before_after.main(str(path))
    a = out["after"]
    assert a["invoices"] == 40 and a["posted"] == 33 and a["touchless_rate"] == 0.7
    assert a["exceptions_by_queue"] == {"ap-data": 5, "non-po": 3, "buyer": 2, "duplicates": 2}
    assert a["duplicates_caught"] == 2 and a["sap_retries"] == 2 and a["audit_chain"] == "verified"
    assert out["before"]["minutes_per_invoice"] > a["minutes_per_invoice"]
