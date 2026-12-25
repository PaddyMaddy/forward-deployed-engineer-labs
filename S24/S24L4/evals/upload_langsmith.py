"""Run the same RAG eval as a LangSmith experiment (dataset + target + evaluators), to compare runs in the LangSmith UI.

Needs LANGSMITH_API_KEY (and LANGSMITH_ENDPOINT for the EU region or self-hosted). Usage: python evals/upload_langsmith.py
"""
import json
import sys
from pathlib import Path

from langsmith import Client

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from app.bot import answer  # noqa: E402

client = Client()
DATASET = "pm-helpdesk-rag-eval"
rows = [json.loads(l) for l in (ROOT / "data" / "rag_eval.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
if not client.has_dataset(dataset_name=DATASET):
    client.create_dataset(DATASET, description="PaddyMaddy helpdesk RAG eval set")
    client.create_examples(dataset_name=DATASET, examples=[
        {"inputs": {"question": r["question"]}, "outputs": {"reference": r["reference"], "relevant_ids": r["relevant_ids"]}} for r in rows])


def target(inputs: dict) -> dict:
    out = answer(inputs["question"], "v2")
    return {"answer": out["answer"], "retrieved_ids": [c["id"] for c in out["contexts"]]}


def retrieval_recall(outputs: dict, reference_outputs: dict) -> dict:
    rel = reference_outputs["relevant_ids"]
    return {"key": "retrieval_recall", "score": sum(r in outputs["retrieved_ids"] for r in rel) / len(rel)}


results = client.evaluate(target, data=DATASET, evaluators=[retrieval_recall], experiment_prefix="helpdesk-v2")
print(results)
