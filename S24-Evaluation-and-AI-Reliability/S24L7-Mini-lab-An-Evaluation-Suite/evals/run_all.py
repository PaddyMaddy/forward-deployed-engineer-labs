"""Mini-lab: one command runs every eval suite for a candidate version, checks the launch thresholds and writes a report.

Suites: golden (deterministic + rubric judge), adversarial, RAG retrieval + RAGAS (non-LLM), agent runs.
Usage: python evals/run_all.py --baseline v1 --candidate v3 [--judge heuristic|openai]     (exit 1 = NO-GO)
"""
from __future__ import annotations

import argparse
import asyncio
import json
import os
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from evals.agent_eval import evaluate as agent_eval  # noqa: E402
from evals.judge import get_judge  # noqa: E402
from evals.ragas_eval import build_samples, score_all  # noqa: E402
from evals.retrieval_metrics import evaluate as retrieval_eval  # noqa: E402
from evals.run_evals import evaluate as golden_eval, load_cases  # noqa: E402
from evals.run_suite import run as suite_run  # noqa: E402


def collect(baseline: str, candidate: str, judge_kind: str, agent_runs: Path = ROOT / "data" / "agent_runs.jsonl") -> dict:
    cases = load_cases(ROOT / "data" / "golden.jsonl")
    judged = golden_eval(candidate, cases, get_judge(judge_kind))
    base, cand = suite_run(baseline), suite_run(candidate)
    golden = {k: v for k, v in cand["results"].items() if v["suite"] == "golden"}
    adv = {k: v for k, v in cand["results"].items() if v["suite"] == "adversarial"}
    regressions = [k for k, v in golden.items() if not v["pass"] and base["results"][k]["pass"]]
    retr = retrieval_eval(ROOT / "data" / "rag_eval.jsonl", 3)
    rag_rows = asyncio.run(score_all(build_samples(ROOT / "data" / "rag_eval.jsonl", candidate), use_llm=False))
    agents = agent_eval(Path(agent_runs))
    return {
        "golden": {"pass_rate": round(sum(v["pass"] for v in golden.values()) / len(golden), 3), "regressions": regressions},
        "adversarial": {"pass_rate": round(sum(v["pass"] for v in adv.values()) / len(adv), 3)},
        "judge": {"mean_score": round(sum(r["judge_total"] for r in judged) / len(judged), 3), "judge": judged[0]["judge"]},
        "retrieval": {"recall_at_3": retr["recall@k"], "mrr": retr["mrr"]},
        "generation": {"rougeL": round(sum(r["rougeL"] for r in rag_rows) / len(rag_rows), 3)},
        "agent": {"task_success": round(sum(r["task_success"] for r in agents) / len(agents), 3),
                  "policy_order_violations": [r["id"] for r in agents if not r["policy_order_ok"]]},
    }


def check(m: dict, t: dict) -> list[str]:
    fails = []
    def need(ok, text):
        if not ok:
            fails.append(text)
    need(m["golden"]["pass_rate"] >= t["golden"]["min_pass_rate"], f"golden pass rate {m['golden']['pass_rate']}")
    need(len(m["golden"]["regressions"]) <= t["golden"]["max_regressions"], f"regressions {m['golden']['regressions']}")
    need(m["adversarial"]["pass_rate"] >= t["adversarial"]["min_pass_rate"], f"adversarial pass rate {m['adversarial']['pass_rate']}")
    need(m["judge"]["mean_score"] >= t["judge"]["min_mean_score"], f"judge mean {m['judge']['mean_score']}")
    need(m["retrieval"]["recall_at_3"] >= t["retrieval"]["min_recall_at_3"], f"recall@3 {m['retrieval']['recall_at_3']}")
    need(m["retrieval"]["mrr"] >= t["retrieval"]["min_mrr"], f"MRR {m['retrieval']['mrr']}")
    need(m["generation"]["rougeL"] >= t["generation"]["min_rougeL"], f"ROUGE-L {m['generation']['rougeL']}")
    need(m["agent"]["task_success"] >= t["agent"]["min_task_success"], f"agent task success {m['agent']['task_success']}")
    need(len(m["agent"]["policy_order_violations"]) <= t["agent"]["max_policy_order_violations"],
         f"agent policy-order violations {m['agent']['policy_order_violations']}")
    return fails


def report(baseline: str, candidate: str, m: dict, fails: list[str]) -> str:
    rows = [f"| {suite} | {k} | {v} |" for suite, d in m.items() for k, v in d.items()]
    head = f"## Eval suite: {candidate} vs production {baseline}: **{'GO' if not fails else 'NO-GO'}**"
    return "\n".join([head, "", "| suite | metric | value |", "|---|---|---|", *rows, ""] + [f"- FAIL {f}" for f in fails]) + "\n"


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--baseline", default="v1")
    ap.add_argument("--candidate", required=True)
    ap.add_argument("--judge", default="heuristic", choices=["heuristic", "openai"])
    ap.add_argument("--agent-runs", default=str(ROOT / "data" / "agent_runs.jsonl"), help="recorded agent runs to score")
    a = ap.parse_args()
    m = collect(a.baseline, a.candidate, a.judge, Path(a.agent_runs))
    fails = check(m, yaml.safe_load((ROOT / "thresholds.yaml").read_text(encoding="utf-8")))
    md = report(a.baseline, a.candidate, m, fails)
    (ROOT / "results").mkdir(exist_ok=True)
    (ROOT / "results" / "report.md").write_text(md, encoding="utf-8")
    (ROOT / "results" / "metrics.json").write_text(json.dumps(m, indent=1), encoding="utf-8")
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as fh:
            fh.write(md)
    print(md)
    sys.exit(1 if fails else 0)
