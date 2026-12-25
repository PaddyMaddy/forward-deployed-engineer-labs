import json
from pathlib import Path

import pytest
import yaml

from to_kto import pairs_to_kto

HERE = Path(__file__).parent


def test_kto_conversion():
    rows = [json.loads(l) for l in (HERE / "data" / "pref_train.jsonl").read_text(encoding="utf-8").splitlines()]
    kto = pairs_to_kto(rows)
    assert len(kto) == 2 * len(rows) and sum(r["label"] for r in kto) == len(rows)
    assert kto[0]["completion"][0]["role"] == "assistant"


def test_dpo_smoke(tmp_path):
    pytest.importorskip("torch")
    import train_dpo
    cfg = yaml.safe_load((HERE / "config" / "dpo_smoke.yaml").read_text(encoding="utf-8"))
    cfg["output_dir"] = str(tmp_path / "smoke-dpo")
    m = train_dpo.run(cfg)
    assert (Path(m["adapter"]) / "adapter_model.safetensors").exists()
    assert set(m["eval"]) >= {"eval_loss", "eval_rewards/accuracies", "eval_rewards/margins"}
    assert m["eval"]["eval_rewards/margins"]["before"] == 0.0     # the policy starts equal to the reference
