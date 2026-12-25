"""Smoke test: the whole SFT path (data -> template -> LoRA -> train -> save -> load -> generate -> merge) on CPU."""
from pathlib import Path

import pytest
import yaml

pytest.importorskip("torch")
import chat_with_adapter  # noqa: E402
import train_sft  # noqa: E402

HERE = Path(__file__).parent


def test_sft_smoke(tmp_path):
    cfg = yaml.safe_load((HERE / "config" / "sft_smoke.yaml").read_text(encoding="utf-8"))
    cfg["output_dir"] = str(tmp_path / "smoke-sft")
    m = train_sft.run(cfg)
    adapter = Path(m["adapter"])
    assert (adapter / "adapter_config.json").exists() and (adapter / "adapter_model.safetensors").exists()
    model, tok = chat_with_adapter.load(cfg["model"], str(adapter))
    text = chat_with_adapter.generate(model, tok, [{"role": "user", "content": "My VPN keeps dropping."}], max_new_tokens=4)
    assert isinstance(text, str)
    out = chat_with_adapter.merge(cfg["model"], str(adapter), str(tmp_path / "merged"))
    assert (out / "config.json").exists() and (out / "model.safetensors").exists()
