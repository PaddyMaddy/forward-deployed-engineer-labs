"""python -m minilab.evaluate [--local]: compare the scam detectors on the test split and on hand-written messages,
with cost per 1,000 messages. LLM rows use your API key if set; otherwise the sample answers (SAMPLE)."""
from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path

from sklearn.metrics import f1_score, precision_score, recall_score
from sklearn.model_selection import train_test_split

from .data import read
from .llm import classify, parse
from .scam import EmbeddingClassifier, red_flags, tfidf_model

HERE = Path(__file__).resolve().parents[1]
PRICE_PER_1K = {"tfidf": 0.0, "embeddings": 0.0, "local": 0.0, "llm (claude-haiku-5-5)": 1000 * (85 * 0.10 + 45 * 0.50) / 1e6}


def scores(y, p) -> dict:
    return {"precision": precision_score(y, p, pos_label="scam", zero_division=0), "recall": recall_score(y, p, pos_label="scam"),
            "f1": f1_score(y, p, pos_label="scam")}


def main(argv: list[str]) -> list[dict]:
    rows = read("messages.csv")
    check = read("check_messages.csv")
    x, y = [r["text"] for r in rows], [r["label"] for r in rows]
    cx, cy = [r["text"] for r in check], [r["label"] for r in check]
    x_tr, x_te, y_tr, y_te = train_test_split(x, y, test_size=0.3, stratify=y, random_state=42)
    results = []
    for name, model in (("tfidf", tfidf_model()), ("embeddings", EmbeddingClassifier())):
        t0 = time.perf_counter()
        model.fit(x_tr, y_tr)
        test = scores(y_te, model.predict(x_te))
        chk = scores(cy, model.predict(cx))
        results.append({"model": name, "test_f1": test["f1"], "check_recall": chk["recall"], "check_precision": chk["precision"],
                        "check_f1": chk["f1"], "seconds": round(time.perf_counter() - t0, 1), "source": "run"})
    llm_name = "llm (claude-haiku-5-5)"
    if os.getenv("ANTHROPIC_API_KEY"):
        preds = [classify(t, "anthropic")["label"] for t in cx]
        src = "live"
    else:
        answers = json.loads((HERE / "samples" / "llm_check_answers.json").read_text(encoding="utf-8"))
        preds = [parse(answers[t])["label"] for t in cx]
        src = "SAMPLE"
    chk = scores(cy, preds)
    results.append({"model": llm_name, "test_f1": None, "check_recall": chk["recall"], "check_precision": chk["precision"], "check_f1": chk["f1"], "seconds": None, "source": src})
    if "--local" in argv:
        from local_model import generate
        from .llm import SYSTEM, prompt
        t0 = time.perf_counter()
        preds = [parse(generate(prompt(t), SYSTEM, max_new_tokens=60)[0])["label"] for t in cx]
        chk = scores(cy, [p if p != "unknown" else "legit" for p in preds])
        results.append({"model": "local (SmolLM2-135M)", "test_f1": None, "check_recall": chk["recall"], "check_precision": chk["precision"],
                        "check_f1": chk["f1"], "seconds": round(time.perf_counter() - t0, 1), "source": f"run, {preds.count('unknown')} unparseable"})
    print(f"{'model':<24} {'test F1':>7} {'check recall':>12} {'check prec.':>11} {'check F1':>8} {'$ / 1k msgs':>11}  source")
    for r in results:
        tf = f"{r['test_f1']:.3f}" if r["test_f1"] is not None else "-"
        price = PRICE_PER_1K.get(r["model"].split(" (")[0] if r["model"].startswith(("tfidf", "embeddings", "local")) else r["model"], 0.0)
        print(f"{r['model']:<24} {tf:>7} {r['check_recall']:>12.2f} {r['check_precision']:>11.2f} {r['check_f1']:>8.2f} {price:>11.4f}  {r['source']}")
    print()
    sample = "Hey, it's Maddy from finance. Are you at your desk? I need a quick favor, text me at my personal number"
    print(f"red flags for: {sample!r}\n  {red_flags(sample)}")
    return results


if __name__ == "__main__":
    main(sys.argv[1:])
