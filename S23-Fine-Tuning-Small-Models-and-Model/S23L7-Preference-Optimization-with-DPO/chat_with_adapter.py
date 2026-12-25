"""Compare the base model with base + LoRA adapter on the test questions; optionally merge the adapter for serving.

Usage:  python chat_with_adapter.py --base Qwen/Qwen3-1.7B --adapter outputs/pm-helpdesk-sft/adapter
        python chat_with_adapter.py ... --merge outputs/pm-helpdesk-sft-merged     (full model folder for vLLM / GGUF)
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from peft import PeftModel
from transformers import AutoModelForCausalLM, AutoTokenizer


def generate(model, tok, messages: list[dict], max_new_tokens: int = 200) -> str:
    inputs = tok.apply_chat_template(messages, add_generation_prompt=True, enable_thinking=False,
                                     return_tensors="pt").to(model.device)
    out = model.generate(**inputs, max_new_tokens=max_new_tokens, do_sample=False)
    return tok.decode(out[0, inputs["input_ids"].shape[1]:], skip_special_tokens=True).strip()


def load(base: str, adapter: str | None):
    tok = AutoTokenizer.from_pretrained(base)
    model = AutoModelForCausalLM.from_pretrained(base, dtype="auto", device_map="auto")
    if adapter:
        model = PeftModel.from_pretrained(model, adapter)
    return model.eval(), tok


def merge(base: str, adapter: str, out: str) -> Path:
    model, tok = load(base, adapter)
    merged = model.merge_and_unload()          # folds the LoRA weights into the base weights
    merged.save_pretrained(out)
    tok.save_pretrained(out)
    return Path(out)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--adapter", required=True)
    ap.add_argument("--test", default="data/sft_test.jsonl")
    ap.add_argument("--max-new-tokens", type=int, default=200)
    ap.add_argument("--merge", help="folder to write the merged model to")
    a = ap.parse_args()
    rows = [json.loads(l) for l in Path(a.test).read_text(encoding="utf-8").splitlines() if l.strip()]
    base_model, tok = load(a.base, None)
    tuned_model, _ = load(a.base, a.adapter)
    for r in rows:
        prompt = r["messages"][:2]                  # system + user; the reference answer is r["messages"][2]
        print(f"### {r['id']}  {prompt[1]['content']}")
        print("--- base :", generate(base_model, tok, prompt, a.max_new_tokens))
        print("--- tuned:", generate(tuned_model, tok, prompt, a.max_new_tokens))
        print("--- reference:", r["messages"][2]["content"].replace("\n", " "))
    if a.merge:
        print("merged model saved to", merge(a.base, a.adapter, a.merge))
