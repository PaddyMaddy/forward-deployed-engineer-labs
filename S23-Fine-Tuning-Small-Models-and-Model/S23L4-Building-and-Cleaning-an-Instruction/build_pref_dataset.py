"""Turn reviewer comparisons into a preference dataset (prompt / chosen / rejected) for DPO.

Ties are dropped (they teach nothing), PII is redacted, and the conversational format is used so the trainer applies
the model's chat template. Usage: python build_pref_dataset.py [--raw data/preference_raw.jsonl] [--out data/processed]
"""
from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

from datasets import load_dataset

from build_sft_dataset import SYSTEM, clean_text
from pii import redact


def to_pair(r: dict) -> dict:
    good, bad = (r["answer_a"], r["answer_b"]) if r["preferred"] == "a" else (r["answer_b"], r["answer_a"])
    question = redact(clean_text(r["question"]))[0]
    return {"prompt": [{"role": "system", "content": SYSTEM}, {"role": "user", "content": question}],
            "chosen": [{"role": "assistant", "content": redact(clean_text(good))[0]}],
            "rejected": [{"role": "assistant", "content": redact(clean_text(bad))[0]}]}


def build(raw: str, out: str, test_size: float = 0.25, seed: int = 42) -> dict:
    ds = load_dataset("json", data_files=raw, split="train")
    report = {"loaded": ds.num_rows, "preferred": dict(sorted(Counter(ds["preferred"]).items()))}
    ds = ds.filter(lambda r: r["preferred"] in ("a", "b"))
    report["after_dropping_ties"] = ds.num_rows
    ds = ds.map(to_pair, remove_columns=ds.column_names)
    split = ds.train_test_split(test_size=test_size, seed=seed)
    report["train"], report["test"] = split["train"].num_rows, split["test"].num_rows
    outdir = Path(out)
    outdir.mkdir(parents=True, exist_ok=True)
    split["train"].to_json(str(outdir / "pref_train.jsonl"), lines=True, force_ascii=False)
    split["test"].to_json(str(outdir / "pref_test.jsonl"), lines=True, force_ascii=False)
    return report


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", default="data/preference_raw.jsonl")
    ap.add_argument("--out", default="data/processed")
    args = ap.parse_args()
    print(json.dumps(build(args.raw, args.out), indent=1))
