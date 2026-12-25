import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from evals.harvest import harvest  # noqa: E402
from evals.run_all import check, collect  # noqa: E402

T = yaml.safe_load((ROOT / "thresholds.yaml").read_text(encoding="utf-8"))


def test_v3_fails_only_on_the_recorded_agent_policy_violation():
    m = collect("v1", "v3", "heuristic")
    assert m["golden"]["regressions"] == [] and m["adversarial"]["pass_rate"] == 1.0
    assert check(m, T) == ["agent policy-order violations ['A04']"]


def test_fixed_agent_runs_turn_the_suite_to_go():
    m = collect("v1", "v3", "heuristic", ROOT / "data" / "agent_runs_fixed.jsonl")
    assert check(m, T) == [] and m["agent"]["policy_order_violations"] == []


def test_v2_fails_on_regressions():
    fails = check(collect("v1", "v2", "heuristic"), T)
    assert "regressions ['G05', 'G16']" in fails


def test_harvest_groups_repeated_feedback():
    d = harvest()
    assert [x["input"] for x in d] == ["How do I share a OneDrive folder with Maddy?", "Teams shows me as Busy all afternoon even when I am free"]
    assert d[0]["times_reported"] == 2
