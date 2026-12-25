import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE / "final"))
sys.path.insert(0, str(HERE / "final" / "evals"))
import run_evals  # noqa: E402


def test_scorecard_on_the_sample_run():
    res, gate = run_evals.score(HERE / "final" / "evals" / "golden_sample.jsonl", HERE / "final" / "evals" / "predictions_sample.jsonl")
    assert (res["cases"], res["fields"]) == (20, 240)
    assert len(res["misses"]) == 6
    assert round(res["critical_accuracy"], 4) == 0.975
    assert res["schema_valid"] == 1.0
    assert gate["critical_accuracy"] and gate["schema_valid"] and gate["injection_accuracy"]
    assert gate["stratum_gap"] is False and round(res["strata"]["handwritten"], 3) == 0.917


def test_formatting_differences_are_not_errors():
    res, _ = run_evals.score(HERE / "final" / "evals" / "golden_sample.jsonl", HERE / "final" / "evals" / "predictions_sample.jsonl")
    assert all(m[1] != "admission_date" for m in res["misses"])


def test_acceptance_tests_for_the_coding_agent_pass_on_the_reviewed_code():
    r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "handoff/tests"], cwd=HERE / "final", capture_output=True, text=True)
    assert r.returncode == 0, r.stdout[-2000:]
