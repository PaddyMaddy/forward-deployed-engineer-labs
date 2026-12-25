import json
import shutil
from pathlib import Path

import pytest

import rollback
import smoke_eval
from triage import triage

HERE = Path(__file__).parent.parent


def test_triage_finds_the_release_and_the_provider_episode():
    r = triage(str(HERE / "incident/metrics.csv"), str(HERE / "incident/deploys.jsonl"))
    first = r["episodes"][0]
    assert first["signal"] == "idk_rate" and first["start"] == "09:42" and first["suspect"]["release"] == "v43"
    provider = [e for e in r["episodes"] if e["signal"] == "provider_429"]
    assert provider and provider[0]["start"] == "10:05"
    assert r["severity"] == "SEV2"


def test_smoke_eval_fails_v43_and_passes_v42():
    assert smoke_eval.evaluate("v43")["hit_rate"] == 0.5
    assert smoke_eval.evaluate("v42")["passed"]


@pytest.fixture
def sandbox(tmp_path, monkeypatch):
    for p in ["releases.json", "golden.jsonl", "kb.json"]:
        shutil.copy(HERE / p, tmp_path / p)
    reg = json.loads((tmp_path / "releases.json").read_text())
    reg["current"] = "v43"                    # the incident's state, also after you ran the rollback yourself
    (tmp_path / "releases.json").write_text(json.dumps(reg, indent=1) + "\n")
    (tmp_path / "incident").mkdir()
    monkeypatch.setattr(rollback, "HERE", tmp_path)
    monkeypatch.setattr(smoke_eval, "HERE", tmp_path)
    return tmp_path


def test_rollback_switches_and_audits(sandbox):
    e = rollback.rollback("v42", "Paddy", "test")
    assert json.loads((sandbox / "releases.json").read_text())["current"] == "v42"
    assert json.loads((sandbox / "incident/audit.jsonl").read_text())["from"] == "v43" and e["smoke_eval_hit_rate"] == 1.0


def test_rollback_refuses_a_failing_release(sandbox):
    with pytest.raises(SystemExit, match="refusing"):
        rollback.rollback("v43", "Paddy", "test")
