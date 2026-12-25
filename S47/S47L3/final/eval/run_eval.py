"""Offline evaluation and launch gate: python eval/run_eval.py  (from the project folder)

Runs every golden question through the real pipeline (retrieval + answerer), scores it with RAGAS non-LLM metrics
and ID-based retrieval checks, compares the averages with eval/thresholds.yaml and exits 1 when the gate fails.
"""
from __future__ import annotations

import asyncio
import json
import sys
import time
import warnings
from pathlib import Path

import yaml

warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from ragas.metrics.collections import NonLLMStringSimilarity, StringPresence  # noqa: E402

from app.answer import Answerer, ExtractiveFakeLLM  # noqa: E402
from app.embeddings import HashingEmbedder  # noqa: E402
from app.ingest import load_folder  # noqa: E402
from app.models import Principal  # noqa: E402
from app.retrieval import hybrid_search  # noqa: E402
from app.store import InMemoryStore, allowed  # noqa: E402

EVAL = ROOT / "eval"


def load_golden() -> list[dict]:
    return [json.loads(x) for x in (EVAL / "golden.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]


async def score_case(case: dict, p: Principal, store, emb, answerer) -> dict:
    t0 = time.perf_counter()
    hits = hybrid_search(store, emb, p, case["question"])
    ans = answerer.answer(case["question"], hits)
    ms = (time.perf_counter() - t0) * 1000
    retrieved = {h.chunk.doc_id for h in hits}
    cited = {c.doc_id for c in ans.citations}
    row = {"id": case["id"], "category": case["category"], "abstained": ans.abstained, "latency_ms": round(ms, 2),
           "acl_leaks": sum(not allowed(p, h.chunk) for h in hits),
           "abstain_ok": ans.abstained == case["must_abstain"]}
    if not case["must_abstain"]:
        row["retrieval_recall"] = len(retrieved & set(case["docs"])) / len(case["docs"])
        row["citation_accuracy"] = (len(cited & set(case["docs"])) / len(cited)) if cited else 0.0
        pres = [(await StringPresence().ascore(reference=fct, response=ans.answer)).value for fct in case["facts"]]
        row["fact_presence"] = sum(pres) / len(pres)
        row["answer_similarity"] = (await NonLLMStringSimilarity().ascore(reference=case["reference"], response=ans.answer)).value
    return row


def summarise(rows: list[dict]) -> dict:
    ans = [r for r in rows if "retrieval_recall" in r]
    avg = lambda k: round(sum(r[k] for r in ans) / len(ans), 3)  # noqa: E731
    lat = sorted(r["latency_ms"] for r in rows)
    return {"cases": len(rows), "retrieval_recall": avg("retrieval_recall"), "citation_accuracy": avg("citation_accuracy"),
            "fact_presence": avg("fact_presence"), "answer_similarity": avg("answer_similarity"),
            "abstention_accuracy": round(sum(r["abstain_ok"] for r in rows) / len(rows), 3),
            "acl_leaks": sum(r["acl_leaks"] for r in rows), "p95_latency_ms": lat[int(0.95 * (len(lat) - 1))]}


def gate(summary: dict, thresholds: dict) -> list[str]:
    fails = []
    for name, rule in thresholds.items():
        if rule.get("judged"):
            continue
        v = summary[name]
        if "min" in rule and v < rule["min"]:
            fails.append(f"{name} {v} < {rule['min']}")
        if "max" in rule and v > rule["max"]:
            fails.append(f"{name} {v} > {rule['max']}")
    return fails


def main() -> int:
    emb = HashingEmbedder()
    store = InMemoryStore(emb)
    store.upsert(load_folder(ROOT / "data" / "policies"))
    answerer = Answerer(ExtractiveFakeLLM())
    personas = json.loads((EVAL / "personas.json").read_text(encoding="utf-8"))
    rows = [asyncio.run(score_case(c, Principal(**personas[c["persona"]]), store, emb, answerer)) for c in load_golden()]
    summary = summarise(rows)
    thresholds = yaml.safe_load((EVAL / "thresholds.yaml").read_text(encoding="utf-8"))
    fails = gate(summary, thresholds)
    (EVAL / "report.json").write_text(json.dumps({"summary": summary, "rows": rows, "failed": fails}, indent=1), encoding="utf-8")
    print(f"{'case':<5} {'category':<13} {'abst':<5} {'recall':>6} {'cite':>5} {'facts':>5} {'sim':>5}")
    for r in rows:
        f = lambda k: f"{r[k]:.2f}" if k in r else "  -  "  # noqa: E731
        print(f"{r['id']:<5} {r['category']:<13} {str(r['abstained'])[0]:<5} {f('retrieval_recall'):>6} "
              f"{f('citation_accuracy'):>5} {f('fact_presence'):>5} {f('answer_similarity'):>5}")
    print("summary:", json.dumps(summary))
    for name, rule in thresholds.items():
        if rule.get("judged"):
            print(f"  {name:<20} needs a judge model: run eval/ragas_llm_eval.py")
    print("LAUNCH GATE:", "PASS" if not fails else "FAIL -> " + "; ".join(fails))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
