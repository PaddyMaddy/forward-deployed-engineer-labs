import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "evals"))
sys.path.insert(0, str(ROOT / "llmops"))
import registry  # noqa: E402
import run_evals  # noqa: E402

from llmops.cost import BudgetExceeded, CostTracker, choose_tier  # noqa: E402


def test_launch_thresholds_pass():
    assert run_evals.main() == 0
    s = json.loads((ROOT / "evals" / "report.json").read_text())["summary"]
    assert s["cases"] == 20 and s["fast_track_false_positives"] == 0


def test_prompt_registry_detects_unreviewed_change(tmp_path, monkeypatch):
    assert registry.check() == []
    import shutil
    shutil.copytree(registry.DIR, tmp_path / "prompts")
    p = tmp_path / "prompts" / "intake_extract.yaml"
    p.write_text(p.read_text().replace("Do not guess.", "Guess if unsure."))
    monkeypatch.setattr(registry, "DIR", tmp_path / "prompts")
    assert registry.check() == ["intake_extract: changed since v3 was reviewed (and the version was not bumped)"]


def test_model_routing_and_budget():
    assert choose_tier(1800, 0.93) == "small" and choose_tier(14000, 0.9) == "large" and choose_tier(900, 0.7) == "large"
    t = CostTracker({**CostTracker.from_config().cfg, "budgets_usd_per_month": {"pm-partners": 1.0}})
    t.charge("pm-partners", 0.85)
    assert t.status("pm-partners") == "warn"
    with pytest.raises(BudgetExceeded):
        t.charge("pm-partners", 0.5)
