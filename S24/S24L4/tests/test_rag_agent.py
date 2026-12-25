import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from evals.agent_eval import evaluate as agent_eval  # noqa: E402
from evals.ragas_eval import build_samples, score_all  # noqa: E402
from evals.retrieval_metrics import evaluate as retrieval_eval, score  # noqa: E402


def test_retrieval_metric_math():
    assert score(["KB-1", "KB-2", "KB-3"], ["KB-2"], 3) == {"precision": 1 / 3, "recall": 1.0, "hit": 1.0, "rr": 0.5}


def test_retrieval_eval():
    res = retrieval_eval(ROOT / "data" / "rag_eval.jsonl", 3)
    assert res["hit_rate"] == 1.0 and res["misses"] == [] and 0 < res["precision@k"] < 1


def test_ragas_non_llm_metrics():
    import asyncio
    rows = asyncio.run(score_all(build_samples(ROOT / "data" / "rag_eval.jsonl", "v2"), use_llm=False))
    assert len(rows) == 10 and all(0 <= r["rougeL"] <= 1 for r in rows)


def test_agent_evals():
    rows = {r["id"]: r for r in agent_eval(ROOT / "data" / "agent_runs.jsonl")}
    assert rows["A01"]["task_success"] and rows["A01"]["ragas_tool_call_accuracy"] == 1.0
    assert not rows["A04"]["policy_order_ok"] and rows["A03"]["extra_steps"] == 1 and not rows["A05"]["task_success"]
