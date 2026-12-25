"""RAGAS metrics (ragas 0.4 metric collections) on the bot's RAG answers.

Always runs the non-LLM metrics (ROUGE-L, string similarity). With --llm it also runs the LLM-graded metrics:
Faithfulness (answer supported by the retrieved context), ContextPrecisionWithReference and ContextRecall.
They need an OpenAI-compatible model: OPENAI_API_KEY + JUDGE_MODEL, or a local Ollama via OPENAI_BASE_URL.
Usage: python evals/ragas_eval.py [--llm]
"""
from __future__ import annotations

import argparse
import asyncio
import json
import os
import sys
from pathlib import Path

from ragas.metrics.collections import NonLLMStringSimilarity, RougeScore

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from app.bot import answer  # noqa: E402


def build_samples(path: Path, version: str) -> list[dict]:
    samples = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            r = json.loads(line)
            out = answer(r["question"], version)
            samples.append({"id": r["id"], "user_input": r["question"], "response": out["answer"],
                            "retrieved_contexts": [c["text"] for c in out["contexts"]], "reference": r["reference"]})
    return samples


async def score_all(samples: list[dict], use_llm: bool) -> list[dict]:
    rouge, sim = RougeScore(rouge_type="rougeL"), NonLLMStringSimilarity()
    llm_metrics = {}
    if use_llm:
        from openai import AsyncOpenAI
        from ragas.llms import llm_factory
        from ragas.metrics.collections import ContextPrecisionWithReference, ContextRecall, Faithfulness
        llm = llm_factory(os.environ.get("JUDGE_MODEL", "gpt-5.4-mini"), client=AsyncOpenAI())
        llm_metrics = {"faithfulness": Faithfulness(llm=llm), "context_precision": ContextPrecisionWithReference(llm=llm),
                       "context_recall": ContextRecall(llm=llm)}
    rows = []
    for s in samples:
        row = {"id": s["id"],
               "rougeL": (await rouge.ascore(reference=s["reference"], response=s["response"])).value,
               "string_similarity": (await sim.ascore(reference=s["reference"], response=s["response"])).value}
        if llm_metrics:
            row["faithfulness"] = (await llm_metrics["faithfulness"].ascore(
                user_input=s["user_input"], response=s["response"], retrieved_contexts=s["retrieved_contexts"])).value
            row["context_precision"] = (await llm_metrics["context_precision"].ascore(
                user_input=s["user_input"], reference=s["reference"], retrieved_contexts=s["retrieved_contexts"])).value
            row["context_recall"] = (await llm_metrics["context_recall"].ascore(
                user_input=s["user_input"], retrieved_contexts=s["retrieved_contexts"], reference=s["reference"])).value
        rows.append({k: round(v, 3) if isinstance(v, float) else v for k, v in row.items()})
    return rows


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--llm", action="store_true", help="also run the LLM-graded RAGAS metrics (needs a model)")
    ap.add_argument("--version", default="v2")
    a = ap.parse_args()
    rows = asyncio.run(score_all(build_samples(ROOT / "data" / "rag_eval.jsonl", a.version), a.llm))
    keys = [k for k in rows[0] if k != "id"]
    print("id   " + "".join(f"{k:>20}" for k in keys))
    for r in rows:
        print(f"{r['id']:<5}" + "".join(f"{r[k]:>20}" for k in keys))
    print("mean " + "".join(f"{round(sum(r[k] for r in rows) / len(rows), 3):>20}" for k in keys))
