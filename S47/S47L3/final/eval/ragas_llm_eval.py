"""LLM-judged RAGAS metrics (Faithfulness, AnswerRelevancy, ContextPrecision) with a judge model.
Needs OPENAI_API_KEY (or change llm_factory's provider). Costs a few cents per run for the 14 answerable cases.
Run: python eval/ragas_llm_eval.py   (after run_eval.py; reads the same golden set)
"""
from __future__ import annotations

import asyncio
import json
import sys
from pathlib import Path

from openai import AsyncOpenAI
from ragas.embeddings.base import embedding_factory
from ragas.llms.base import llm_factory
from ragas.metrics.collections import AnswerRelevancy, ContextPrecision, Faithfulness

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "eval"))
sys.path.insert(0, str(ROOT / "backend"))
from run_eval import load_golden  # noqa: E402

from app.answer import Answerer, OpenAIChatLLM  # noqa: E402
from app.embeddings import HashingEmbedder  # noqa: E402
from app.ingest import load_folder  # noqa: E402
from app.models import Principal  # noqa: E402
from app.retrieval import hybrid_search  # noqa: E402
from app.store import InMemoryStore  # noqa: E402


async def main() -> None:
    client = AsyncOpenAI()
    judge = llm_factory("gpt-4o-mini", client=client)
    emb_judge = embedding_factory("openai", model="text-embedding-3-small", client=client)
    faith, relevancy, precision = Faithfulness(llm=judge), AnswerRelevancy(llm=judge, embeddings=emb_judge), ContextPrecision(llm=judge)
    emb = HashingEmbedder()
    store = InMemoryStore(emb)
    store.upsert(load_folder(ROOT / "data" / "policies"))
    answerer = Answerer(OpenAIChatLLM())
    personas = json.loads((ROOT / "eval" / "personas.json").read_text(encoding="utf-8"))
    scores = {"faithfulness": [], "answer_relevancy": [], "context_precision": []}
    for case in [c for c in load_golden() if not c["must_abstain"]]:
        p = Principal(**personas[case["persona"]])
        hits = hybrid_search(store, emb, p, case["question"])
        ans = answerer.answer(case["question"], hits)
        ctx = [h.chunk.text for h in hits]
        scores["faithfulness"].append((await faith.ascore(user_input=case["question"], response=ans.answer, retrieved_contexts=ctx)).value)
        scores["answer_relevancy"].append((await relevancy.ascore(user_input=case["question"], response=ans.answer)).value)
        scores["context_precision"].append((await precision.ascore(user_input=case["question"], reference=case["reference"], retrieved_contexts=ctx)).value)
    print({k: round(sum(v) / len(v), 3) for k, v in scores.items()})


if __name__ == "__main__":
    asyncio.run(main())
