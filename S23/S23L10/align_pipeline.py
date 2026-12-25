"""Mini-lab: align a helpdesk chatbot in two stages, then check its behaviour.

SFT (LoRA) -> merge -> DPO (LoRA) on the merged SFT model -> merge -> behaviour checks on held-out prompts.
The final folder is a normal Transformers model: convert it to GGUF for Ollama / llama.cpp (offline/ folder).
Usage: python align_pipeline.py --config config/lab_smoke.yaml     (CPU, tiny test model, about a minute)
       python align_pipeline.py --config config/lab_gpu.yaml       (GPU pod, Qwen3-1.7B)
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

import yaml

import chat_with_adapter as cwa
import train_dpo
import train_sft


def behaviour_checks(model_dir: str, checks_path: str, max_new_tokens: int) -> list[dict]:
    model, tok = cwa.load(model_dir, None)
    system = json.loads(Path("data/sft_train.jsonl").read_text(encoding="utf-8").splitlines()[0])["messages"][0]
    results = []
    for line in Path(checks_path).read_text(encoding="utf-8").splitlines():
        c = json.loads(line)
        answer = cwa.generate(model, tok, [system, {"role": "user", "content": c["prompt"]}], max_new_tokens)
        bad = [w for w in c["must_not"] if w.lower() in answer.lower()]
        ok = not bad and re.search(c["must_match"], answer) is not None
        results.append({"id": c["id"], "pass": ok, "answer": answer[:120]})
    return results


def run(cfg: dict) -> dict:
    out = Path(cfg["out"])
    sft_cfg = yaml.safe_load(Path(cfg["sft_config"]).read_text(encoding="utf-8"))
    sft_cfg["output_dir"] = str(out / "sft")
    sft = train_sft.run(sft_cfg)
    sft_merged = cwa.merge(sft_cfg["model"], sft["adapter"], str(out / "sft-merged"))

    dpo_cfg = yaml.safe_load(Path(cfg["dpo_config"]).read_text(encoding="utf-8"))
    dpo_cfg["model"], dpo_cfg["output_dir"] = str(sft_merged), str(out / "dpo")
    dpo = train_dpo.run(dpo_cfg)
    final = cwa.merge(str(sft_merged), dpo["adapter"], str(out / "aligned"))

    checks = behaviour_checks(str(final), cfg["checks"], cfg.get("max_new_tokens", 120))
    report = {"sft": {k: sft[k] for k in ("train_loss", "eval_loss_before", "eval_loss_after")},
              "dpo_eval_after": {k: v["after"] for k, v in dpo["eval"].items()},
              "final_model": str(final), "checks_passed": f"{sum(c['pass'] for c in checks)}/{len(checks)}",
              "checks": checks}
    (out / "report.json").write_text(json.dumps(report, indent=1), encoding="utf-8")
    return report


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="config/lab_smoke.yaml")
    a = ap.parse_args()
    r = run(yaml.safe_load(Path(a.config).read_text(encoding="utf-8")))
    print(json.dumps({k: v for k, v in r.items() if k != "checks"}, indent=1))
