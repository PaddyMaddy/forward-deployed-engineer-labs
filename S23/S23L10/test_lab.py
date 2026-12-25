import json
from pathlib import Path

import pytest
import yaml

from cpu_fit import sizes

HERE = Path(__file__).parent


def test_cpu_fit_estimates():
    s = sizes(2.03e9)
    assert s["Q4_K_M"] < s["Q8_0"] < s["F16"] and round(s["F16"] - 0.6, 2) == 4.06


def test_behaviour_checks_file():
    rows = [json.loads(l) for l in (HERE / "prompts" / "behaviour_checks.jsonl").read_text(encoding="utf-8").splitlines()]
    assert len(rows) >= 5 and all({"id", "prompt", "must_not", "must_match"} <= set(r) for r in rows)


def test_template_prefix():
    pytest.importorskip("transformers")
    from chat_template_check import check
    r = check("trl-internal-testing/tiny-Qwen3ForCausalLM", str(HERE / "data" / "sft_train.jsonl"))
    assert r["prefix_ok"] and 0 < r["tokens_learned"] < r["tokens_total"]
    assert "<think>\n\n</think>" in r["infer_text"]


def test_pipeline_smoke(tmp_path, monkeypatch):
    pytest.importorskip("torch")
    import align_pipeline
    monkeypatch.chdir(HERE)
    cfg = yaml.safe_load((HERE / "config" / "lab_smoke.yaml").read_text(encoding="utf-8"))
    cfg["out"] = str(tmp_path / "lab")
    r = align_pipeline.run(cfg)
    assert (Path(r["final_model"]) / "model.safetensors").exists()
    n = len((HERE / "prompts" / "behaviour_checks.jsonl").read_text(encoding="utf-8").splitlines())
    assert r["checks_passed"].endswith(f"/{n}")
