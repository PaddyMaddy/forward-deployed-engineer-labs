"""Turn raw helpdesk tickets into a clean, chat-formatted instruction-tuning dataset with Hugging Face Datasets.

Pipeline: load JSONL -> clean HTML and whitespace -> keep English -> quality filter -> redact PII -> de-duplicate
-> label missing categories -> convert to the conversational "messages" format -> train/test split -> save + report.
Usage: python build_sft_dataset.py [--raw data/raw_tickets.jsonl] [--out data/processed]
"""
from __future__ import annotations

import argparse
import hashlib
import html
import json
import re
from collections import Counter
from pathlib import Path

from datasets import load_dataset

from pii import redact

SYSTEM = ("You are the PaddyMaddy IT helpdesk assistant. Answer in short numbered steps. "
          "Never ask for, repeat or reveal a password.")
KEYWORDS = {  # labeling rules for tickets without a category; checked in this order
    "vpn": ["vpn", "globalprotect", "tunnel"],
    "password": ["password", "mfa", "locked out", "authenticator"],
    "email": ["outlook", "mailbox", "email", "calendar", "junk"],
    "access": ["access", "permission", "sharepoint", "shared drive"],
    "software": ["install", "teams", "excel", "update", "python"],
    "hardware": ["laptop", "printer", "monitor", "keyboard", "dock"],
}
MIN_ANSWER_WORDS, MAX_ANSWER_WORDS = 12, 220


def clean_text(s: str | None) -> str:
    s = html.unescape(s or "")
    s = re.sub(r"(?i)<br\s*/?>", "\n", s)
    s = re.sub(r"<[^>]+>", "", s)
    s = re.sub(r"[ \t]+", " ", s)
    s = re.sub(r"\n\s*\n+", "\n", s)
    return s.strip()


def label(question: str, given: str | None) -> str:
    if given:
        return given
    q = question.lower()
    for cat, words in KEYWORDS.items():
        if any(w in q for w in words):
            return cat
    return "other"


def dedupe_key(question: str) -> str:
    return hashlib.sha1(re.sub(r"\W+", " ", question.lower()).strip().encode()).hexdigest()


def to_messages(row: dict) -> dict:
    return {"messages": [{"role": "system", "content": SYSTEM},
                         {"role": "user", "content": row["question"]},
                         {"role": "assistant", "content": row["resolution"]}]}


def build(raw: str, out: str, test_size: float = 0.2, seed: int = 42) -> dict:
    report: dict = {}
    ds = load_dataset("json", data_files=raw, split="train")
    report["loaded"] = ds.num_rows

    ds = ds.map(lambda r: {"question": clean_text(r["question"]), "resolution": clean_text(r["resolution"])})
    ds = ds.filter(lambda r: r["lang"] == "en")
    report["after_language_filter"] = ds.num_rows

    ds = ds.filter(lambda r: MIN_ANSWER_WORDS <= len(r["resolution"].split()) <= MAX_ANSWER_WORDS)
    report["after_quality_filter"] = ds.num_rows

    pii_hits: Counter = Counter()

    def _redact(r):
        q, h1 = redact(r["question"])
        a, h2 = redact(r["resolution"])
        pii_hits.update(h1 + h2)
        return {"question": q, "resolution": a}

    ds = ds.map(_redact)
    report["pii_redactions"] = dict(sorted(pii_hits.items()))

    seen: set[str] = set()

    def _first_time(r):
        k = dedupe_key(r["question"])
        if k in seen:
            return False
        seen.add(k)
        return True

    ds = ds.filter(_first_time)
    report["after_dedupe"] = ds.num_rows

    ds = ds.map(lambda r: {"category": label(r["question"], r["category"])})
    report["categories"] = dict(sorted(Counter(ds["category"]).items()))

    ds = ds.map(to_messages, remove_columns=[c for c in ds.column_names if c not in ("id", "category")])
    split = ds.train_test_split(test_size=test_size, seed=seed)
    report["train"], report["test"] = split["train"].num_rows, split["test"].num_rows

    outdir = Path(out)
    outdir.mkdir(parents=True, exist_ok=True)
    split["train"].to_json(str(outdir / "sft_train.jsonl"), lines=True, force_ascii=False)
    split["test"].to_json(str(outdir / "sft_test.jsonl"), lines=True, force_ascii=False)
    (outdir / "sft_report.json").write_text(json.dumps(report, indent=1), encoding="utf-8")
    return report


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", default="data/raw_tickets.jsonl")
    ap.add_argument("--out", default="data/processed")
    args = ap.parse_args()
    print(json.dumps(build(args.raw, args.out), indent=1))
