import json
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import build_record  # noqa: E402
import collect_evidence  # noqa: E402


def test_live_controls_pass():
    ev = collect_evidence.collect()
    assert all(ev[k]["pass"] for k in ("DATA-1", "DATA-2", "DATA-3", "HUM-1"))


def test_starter_not_ready_final_ready():
    (ROOT / "evidence").mkdir(exist_ok=True)
    (ROOT / "evidence" / "controls_check.json").write_text(json.dumps(collect_evidence.collect()), encoding="utf-8")
    starter = build_record.check(ROOT / "starter" / "governance" / "checklist.yaml")[0]
    assert [b.split(":")[0] for b in starter] == ["NIST-MANAGE", "SEC-1"]
    assert build_record.check()[0] == []


def test_retention_mismatch_is_caught(monkeypatch):
    real = yaml.safe_load
    def patched(text):
        d = real(text)
        if isinstance(d, dict) and "classes" in d:          # config/retention.yaml
            d["classes"]["chat"]["days"] = 90
        return d
    monkeypatch.setattr(build_record.yaml, "safe_load", patched)
    assert any("retention chat: record says 30 days, config says 90" in b for b in build_record.check()[0])
