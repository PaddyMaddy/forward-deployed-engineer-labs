"""Preference optimization with DPO (TRL DPOTrainer) on top of the SFT model, with a LoRA adapter.

With a PEFT adapter no second copy of the model is loaded: the reference model is the same weights with the adapter
switched off. Prints the preference metrics on the held-out pairs before and after training.
Usage:  python train_dpo.py --config config/dpo_qwen3_lora.yaml   |   python train_dpo.py --config config/dpo_smoke.yaml
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import yaml
from datasets import load_dataset
from peft import LoraConfig
from trl import DPOConfig, DPOTrainer

SHOW = ("eval_loss", "eval_rewards/accuracies", "eval_rewards/margins", "eval_rewards/chosen", "eval_rewards/rejected")


def run(cfg: dict) -> dict:
    data = load_dataset("json", data_files={"train": cfg["data"]["train"], "test": cfg["data"]["test"]})
    args = DPOConfig(output_dir=cfg["output_dir"], **cfg["train"])
    trainer = DPOTrainer(model=cfg["model"], args=args, train_dataset=data["train"], eval_dataset=data["test"],
                         peft_config=LoraConfig(task_type="CAUSAL_LM", **cfg["lora"]))
    before = trainer.evaluate()
    result = trainer.train()
    after = trainer.evaluate()
    adapter = Path(cfg["output_dir"]) / "adapter"
    trainer.save_model(str(adapter))
    table = {k: {"before": round(before[k], 5), "after": round(after[k], 5)} for k in SHOW if k in before}
    metrics = {"model": cfg["model"], "beta": args.beta, "loss_type": args.loss_type,
               "train_loss": round(result.metrics["train_loss"], 5), "eval": table, "adapter": str(adapter)}
    (Path(cfg["output_dir"]) / "metrics.json").write_text(json.dumps(metrics, indent=1), encoding="utf-8")
    return metrics


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="config/dpo_qwen3_lora.yaml")
    a = ap.parse_args()
    print(json.dumps(run(yaml.safe_load(Path(a.config).read_text(encoding="utf-8"))), indent=1))
