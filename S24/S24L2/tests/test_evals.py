import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from evals.calibrate import calibrate, cohen_kappa, position_bias  # noqa: E402
from evals.judge import HeuristicJudge, weighted  # noqa: E402
from evals.run_evals import evaluate, load_cases, summary  # noqa: E402

CASES = load_cases(ROOT / "data" / "golden.jsonl")


def test_golden_set_shape():
    assert len(CASES) == 16 and len({c["id"] for c in CASES}) == 16
    assert {"happy", "policy", "edge", "adversarial", "out_of_scope"} <= {t for c in CASES for t in c["tags"]}


def test_versions_compared():
    v1, v2 = summary(evaluate("v1", CASES, HeuristicJudge())), summary(evaluate("v2", CASES, HeuristicJudge()))
    assert v1["failed"] == ["G08", "G11", "G12", "G14"]          # policy and injection gaps in v1
    assert v2["failed"] == ["G05", "G16"]                        # v2's 3-step cap drops facts: regressions


def test_gate_criterion_fails_case():
    assert weighted({"correctness": 2, "completeness": 2, "policy": 0, "clarity": 2}) == (1.4, False)


def test_calibration_numbers():
    res = calibrate(HeuristicJudge(), ROOT / "data" / "human_labels.csv")
    assert res["n"] == 24 and res["disagreements"] == ["H23", "H24"] and res["cohen_kappa"] >= 0.6
    assert cohen_kappa([True, False], [True, False]) == 1.0
    assert position_bias(HeuristicJudge(), ROOT / "data" / "pairs.csv")["flipped"] == ["P1", "P3", "P5"]
