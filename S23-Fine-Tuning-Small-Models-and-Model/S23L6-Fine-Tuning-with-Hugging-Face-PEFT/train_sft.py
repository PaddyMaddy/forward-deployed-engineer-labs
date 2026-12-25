"""Supervised fine-tuning (SFT) with LoRA or QLoRA, using TRL's SFTTrainer (the Transformers Trainer underneath).

Usage:  python train_sft.py --config config/sft_qwen3_lora.yaml      (GPU pod, real model)
        python train_sft.py --config config/sft_smoke.yaml           (CPU smoke run, tiny test model, about 10 s)
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import yaml
from datasets import load_dataset
from peft import LoraConfig
from trl import SFTConfig, SFTTrainer


def quantization(cfg: dict):
    """QLoRA: load the frozen base model in 4-bit NF4; only the LoRA adapters train (in bf16). Needs a CUDA GPU."""
    if not cfg.get("qlora"):
        return None
    import torch
    from transformers import BitsAndBytesConfig
    return BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4",
                              bnb_4bit_compute_dtype=torch.bfloat16, bnb_4bit_use_double_quant=True)


def run(cfg: dict) -> dict:
    data = load_dataset("json", data_files={"train": cfg["data"]["train"], "test": cfg["data"]["test"]})
    args = SFTConfig(output_dir=cfg["output_dir"], **cfg["train"])
    trainer = SFTTrainer(model=cfg["model"], args=args, train_dataset=data["train"], eval_dataset=data["test"],
                         peft_config=LoraConfig(task_type="CAUSAL_LM", **cfg["lora"]),
                         quantization_config=quantization(cfg))
    trainer.model.print_trainable_parameters()
    before = trainer.evaluate()["eval_loss"]
    result = trainer.train()
    after = trainer.evaluate()["eval_loss"]
    adapter = Path(cfg["output_dir"]) / "adapter"
    trainer.save_model(str(adapter))                       # saves only the LoRA adapter (a few tens of MB), not the base model
    metrics = {"model": cfg["model"], "train_loss": round(result.metrics["train_loss"], 4),
               "eval_loss_before": round(before, 4), "eval_loss_after": round(after, 4),
               "train_runtime_s": round(result.metrics["train_runtime"], 1), "adapter": str(adapter)}
    (Path(cfg["output_dir"]) / "metrics.json").write_text(json.dumps(metrics, indent=1), encoding="utf-8")
    return metrics


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="config/sft_qwen3_lora.yaml")
    a = ap.parse_args()
    print(json.dumps(run(yaml.safe_load(Path(a.config).read_text(encoding="utf-8"))), indent=1))
