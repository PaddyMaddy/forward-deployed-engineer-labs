import json
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "eval"))
import run_eval  # noqa: E402


def test_golden_set_is_well_formed():
    cases = run_eval.load_golden()
    assert len(cases) >= 15 and len({c["id"] for c in cases}) == len(cases)
    cats = {c["category"] for c in cases}
    assert {"fact", "paraphrase", "acl-denied", "acl-allowed", "cross-tenant", "out-of-scope"} <= cats
    assert all(c["docs"] and c["facts"] for c in cases if not c["must_abstain"])


def test_launch_gate_passes_and_writes_report():
    assert run_eval.main() == 0
    rep = json.loads((ROOT / "eval" / "report.json").read_text())
    assert rep["failed"] == [] and rep["summary"]["acl_leaks"] == 0


def test_gate_blocks_a_bad_run():
    th = yaml.safe_load((ROOT / "eval" / "thresholds.yaml").read_text())
    bad = {"retrieval_recall": 0.7, "citation_accuracy": 1, "fact_presence": 1, "answer_similarity": 1,
           "abstention_accuracy": 1, "acl_leaks": 1}
    fails = run_eval.gate(bad, th)
    assert any(f.startswith("retrieval_recall") for f in fails) and any(f.startswith("acl_leaks") for f in fails)
