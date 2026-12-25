"""4-bit AWQ weight quantization for vLLM with LLM Compressor (the vLLM project's tool; AutoAWQ is deprecated).

Needs a CUDA GPU. Calibration uses a few hundred of your own prompts, so the scales fit your traffic.
Usage: python awq_quantize.py --model outputs/pm-helpdesk-dpo-merged --out outputs/pm-helpdesk-awq
"""
import argparse
import json
from pathlib import Path

from datasets import Dataset
from llmcompressor import oneshot
from llmcompressor.modifiers.quantization import QuantizationModifier
from llmcompressor.modifiers.transform.awq import AWQModifier
from transformers import AutoModelForCausalLM, AutoTokenizer

ap = argparse.ArgumentParser()
ap.add_argument("--model", required=True)
ap.add_argument("--out", required=True)
ap.add_argument("--calib", default="data/sft_train.jsonl")
a = ap.parse_args()

model = AutoModelForCausalLM.from_pretrained(a.model, dtype="auto")
tok = AutoTokenizer.from_pretrained(a.model)
rows = [json.loads(l) for l in Path(a.calib).read_text(encoding="utf-8").splitlines() if l.strip()]
calib = Dataset.from_list([{"text": tok.apply_chat_template(r["messages"], tokenize=False)} for r in rows])

recipe = [AWQModifier(),
          QuantizationModifier(ignore=["lm_head"], scheme="W4A16_ASYM", targets=["Linear"])]
oneshot(model=model, dataset=calib, recipe=recipe, max_seq_length=1024, num_calibration_samples=len(rows))
model.save_pretrained(a.out, save_compressed=True)      # compressed-tensors format; vLLM detects it by itself
tok.save_pretrained(a.out)
print("saved", a.out)
