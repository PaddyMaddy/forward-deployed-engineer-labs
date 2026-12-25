"""Retrieval metrics from labelled relevant documents: precision@k, recall@k, hit rate and MRR.

These need no LLM: each eval question lists the KB ids that answer it (relevant_ids), so retrieval can be scored exactly.
Usage: python evals/retrieval_metrics.py [--k 3]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from app.bot import retrieve  # noqa: E402


def score(retrieved: list[str], relevant: list[str], k: int) -> dict:
    top = retrieved[:k]
    hits = [d for d in top if d in relevant]
    rank = next((i + 1 for i, d in enumerate(retrieved) if d in relevant), None)
    return {"precision": len(hits) / k, "recall": len(set(hits)) / len(relevant), "hit": float(bool(hits)),
            "rr": 1 / rank if rank else 0.0}


def evaluate(path: Path, k: int) -> dict:
    rows = [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]
    per = []
    for r in rows:
        got = [kid for kid, _ in retrieve(r["question"], k=k)]
        per.append({"id": r["id"], "retrieved": got, "relevant": r["relevant_ids"], **score(got, r["relevant_ids"], k)})
    mean = lambda key: round(sum(p[key] for p in per) / len(per), 3)  # noqa: E731
    return {"k": k, "precision@k": mean("precision"), "recall@k": mean("recall"), "hit_rate": mean("hit"), "mrr": mean("rr"),
            "misses": [p["id"] for p in per if p["recall"] < 1], "per_question": per}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--k", type=int, default=3)
    ap.add_argument("--data", default=str(ROOT / "data" / "rag_eval.jsonl"))
    a = ap.parse_args()
    res = evaluate(Path(a.data), a.k)
    for p in res.pop("per_question"):
        print(f"{p['id']}  retrieved {p['retrieved']}  relevant {p['relevant']}  P={p['precision']:.2f} R={p['recall']:.2f}")
    print(json.dumps(res, indent=1))
