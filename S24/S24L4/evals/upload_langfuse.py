"""Run the same RAG eval as a Langfuse experiment on a Langfuse dataset (SDK v5: experiments are recorded as traces).

Needs LANGFUSE_PUBLIC_KEY, LANGFUSE_SECRET_KEY and LANGFUSE_BASE_URL (cloud region or self-hosted).
Usage: python evals/upload_langfuse.py
"""
import json
import sys
from pathlib import Path

from langfuse import Evaluation, get_client

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from app.bot import answer  # noqa: E402

langfuse = get_client()
DATASET = "pm-helpdesk-rag-eval"
rows = [json.loads(l) for l in (ROOT / "data" / "rag_eval.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
langfuse.create_dataset(name=DATASET, description="PaddyMaddy helpdesk RAG eval set")
for r in rows:
    langfuse.create_dataset_item(dataset_name=DATASET, id=f"pm-{r['id']}", input={"question": r["question"]},
                                 expected_output={"reference": r["reference"], "relevant_ids": r["relevant_ids"]})


def task(*, item, **kwargs):
    out = answer(item.input["question"], "v2")
    return {"answer": out["answer"], "retrieved_ids": [c["id"] for c in out["contexts"]]}


def retrieval_recall(*, input, output, expected_output, metadata, **kwargs):
    rel = expected_output["relevant_ids"]
    return Evaluation(name="retrieval_recall", value=sum(r in output["retrieved_ids"] for r in rel) / len(rel))


result = langfuse.get_dataset(DATASET).run_experiment(name="helpdesk-v2", task=task, evaluators=[retrieval_recall])
print(result.format())
langfuse.flush()
