"""Check the chat template: the model must see the same layout in training and at inference.

1. Render one training row (system, user, assistant) with the tokenizer's own chat template.
2. Render the inference prompt (system + user + generation prompt, thinking off) and check it is an exact prefix of
   the training text; if it is not, the fine-tuned model is served with a layout it never saw.
3. Count the tokens the SFT loss learns from with assistant_only_loss: everything after that prefix.
Usage: python chat_template_check.py [--model Qwen/Qwen3-1.7B] [--data data/sft_train.jsonl]
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from transformers import AutoTokenizer


def check(model: str, data: str) -> dict:
    tok = AutoTokenizer.from_pretrained(model)
    row = json.loads(Path(data).read_text(encoding="utf-8").splitlines()[0])
    train_text = tok.apply_chat_template(row["messages"], tokenize=False)
    infer_text = tok.apply_chat_template(row["messages"][:2], tokenize=False, add_generation_prompt=True,
                                         enable_thinking=False)
    n_all = len(tok(train_text, add_special_tokens=False)["input_ids"])
    n_prompt = len(tok(infer_text, add_special_tokens=False)["input_ids"])
    return {"train_text": train_text, "infer_text": infer_text, "prefix_ok": train_text.startswith(infer_text),
            "tokens_total": n_all, "tokens_learned": n_all - n_prompt}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="trl-internal-testing/tiny-Qwen3ForCausalLM")
    ap.add_argument("--data", default="data/sft_train.jsonl")
    a = ap.parse_args()
    r = check(a.model, a.data)
    print("=== training text (what SFT sees)\n" + r["train_text"])
    print("=== inference prompt (what the server sends)\n" + r["infer_text"])
    print(f"=== prompt is a prefix of the training text: {r['prefix_ok']}")
    print(f"=== tokens: {r['tokens_total']} in the row, {r['tokens_learned']} learned (assistant part only)")
