import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "evals"))
import add_feedback_cases  # noqa: E402
import run_slice_evals  # noqa: E402


def test_corrections_become_regression_cases(tmp_path):
    rows = add_feedback_cases.convert(ROOT / "feedback" / "reviewer_feedback.csv", tmp_path / "r.jsonl")
    cases = [json.loads(x) for x in (tmp_path / "r.jsonl").read_text(encoding="utf-8").splitlines()]
    assert len(rows) == 3 and cases[0]["field"] == "claimed_amount"


def test_eval_gate_passes_for_the_current_extractor():
    r = run_slice_evals.run()
    assert (r["field_accuracy"], r["route_accuracy"], r["gate"]) == (1.0, 1.0, True)


def test_eval_catches_the_old_extractor():
    old = ROOT.parent / "starter" / "claimpilot-slice" / "app" / "extract.py"
    if not old.exists():
        return
    r = run_slice_evals.run(old)
    assert r["field_accuracy"] < 1.0 and r["gate"] is False and any("c04_ocr_noise.txt total_charges" in m for m in r["misses"])
