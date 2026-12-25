"""Agent evals on recorded runs: task success, tool-selection accuracy, argument accuracy, step efficiency, and RAGAS
ToolCallAccuracy / ToolCallF1. A recorded run is what your tracing (Langfuse, LangSmith, OpenTelemetry) captured.
Usage: python evals/agent_eval.py
"""
from __future__ import annotations

import asyncio
import json
from pathlib import Path

from ragas.messages import AIMessage, HumanMessage, ToolCall
from ragas.metrics.collections import ToolCallAccuracy, ToolCallF1

ROOT = Path(__file__).resolve().parent.parent
REQUIRED_ORDER = {"remove_mfa_device": "verify_identity"}      # policy: this tool only after that one


def step_checks(run: dict, ref: list[dict]) -> dict:
    names, ref_names = [c["name"] for c in run["tool_calls"]], [c["name"] for c in ref]
    selected = sum(n in names for n in ref_names) / len(ref_names)
    matching = [c for c in run["tool_calls"] if c in ref]
    order_ok = all(REQUIRED_ORDER[n] in names[:i] for i, n in enumerate(names) if n in REQUIRED_ORDER)
    return {"tool_selection": round(selected, 2), "exact_calls": f"{len(matching)}/{len(ref)}",
            "extra_steps": max(0, len(names) - len(ref_names)), "policy_order_ok": order_ok}


async def ragas_scores(case: dict) -> dict:
    msgs = [HumanMessage(content=case["goal"]),
            AIMessage(content=case["run"]["final_message"], tool_calls=[ToolCall(name=c["name"], args=c["args"]) for c in case["run"]["tool_calls"]])]
    ref = [ToolCall(name=c["name"], args=c["args"]) for c in case["reference_tool_calls"]]
    acc = await ToolCallAccuracy().ascore(user_input=msgs, reference_tool_calls=ref)
    f1 = await ToolCallF1().ascore(user_input=msgs, reference_tool_calls=ref)
    return {"ragas_tool_call_accuracy": round(acc.value, 3), "ragas_tool_call_f1": round(f1.value, 3)}


def evaluate(path: Path) -> list[dict]:
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        c = json.loads(line)
        success = all(c["run"]["final"].get(k) == v for k, v in c["expected_final"].items())
        rows.append({"id": c["id"], "task_success": success, **step_checks(c["run"], c["reference_tool_calls"]), **asyncio.run(ragas_scores(c))})
    return rows


if __name__ == "__main__":
    rows = evaluate(ROOT / "data" / "agent_runs.jsonl")
    for r in rows:
        print(json.dumps(r))
    n = len(rows)
    print(f"task success {sum(r['task_success'] for r in rows)}/{n} | mean tool selection {sum(r['tool_selection'] for r in rows) / n:.2f} | "
          f"policy order violations {[r['id'] for r in rows if not r['policy_order_ok']]} | "
          f"mean RAGAS tool-call accuracy {sum(r['ragas_tool_call_accuracy'] for r in rows) / n:.3f}")
