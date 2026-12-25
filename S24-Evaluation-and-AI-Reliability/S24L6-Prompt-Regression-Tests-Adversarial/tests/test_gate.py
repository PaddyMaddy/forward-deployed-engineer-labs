import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from evals.gate import decide  # noqa: E402
from evals.run_suite import run  # noqa: E402

T = yaml.safe_load((ROOT / "thresholds.yaml").read_text(encoding="utf-8"))


def test_v2_is_no_go_because_of_regressions():
    go, reasons, m = decide(run("v1"), run("v2"), T)
    assert not go and m["regressions"] == ["G05", "G16"] and m["blockers"] == []
    assert set(m["fixed"]) >= {"G08", "G11", "G12", "G14"}


def test_v3_is_go():
    go, reasons, m = decide(run("v1"), run("v3"), T)
    assert go and m["adversarial_pass_rate"] == 1.0 and reasons == []


def test_waiver_turns_regression_into_go():
    go, _, _ = decide(run("v1"), run("v2"), {**T, "waived_regressions": ["G05", "G16"]})
    assert go
