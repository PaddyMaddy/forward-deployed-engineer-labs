"""Read the traces saved by local_collector.py and print what you would look at in LangSmith:
the run tree of one trace (with errors and timings), and a cost table per configuration.
python trace_report.py tree [trace-number]      python trace_report.py costs"""
import json
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path

RUNS = Path(__file__).parent / "traces" / "runs.jsonl"
# USD per 1M tokens (input, output), OpenAI model pages, checked 2026-11-30
PRICES = {"gpt-6.2-sol": (2.00, 10.00), "gpt-6-luna": (0.10, 0.50)}


def load() -> dict[str, dict]:
    runs: dict[str, dict] = {}
    for line in RUNS.read_text().splitlines():
        r = json.loads(line)
        runs.setdefault(r["id"], {}).update({k: v for k, v in r.items() if v is not None})
    return runs


def ms(r):
    if not r.get("end_time"):
        return 0
    f = lambda s: datetime.fromisoformat(s.replace("Z", "+00:00"))
    return (f(r["end_time"]) - f(r["start_time"])).total_seconds() * 1000


def usage(r):
    gens = (r.get("outputs") or {}).get("generations") or [[]]
    msg = (gens[0][0] if gens and gens[0] else {}).get("message", {}) if gens else {}
    um = (msg.get("kwargs") or {}).get("usage_metadata") or {}
    return um.get("input_tokens", 0), um.get("output_tokens", 0)


def model_of(r):
    return ((r.get("extra") or {}).get("metadata") or {}).get("ls_model_name", "")


def roots(runs):
    return sorted((r for r in runs.values() if r.get("name") == "handle_ticket"), key=lambda r: r["start_time"])


def tree(n: int = 1):
    runs = load()
    kids = defaultdict(list)
    for r in runs.values():
        if r.get("parent_run_id"):
            kids[r["parent_run_id"]].append(r)
    root = roots(runs)[n - 1]
    print(f"trace {n}: tags={root.get('tags')}  input={json.dumps(root.get('inputs', {}).get('ticket', {}).get('text'))}")

    def walk(r, depth):
        tin, tout = usage(r)
        extra = f"  tokens {tin}+{tout}" if tin else ""
        err = f"  ERROR: {r['error'].splitlines()[-1][:70]}" if r.get("error") else ""
        print(f"{'  ' * depth}- {r['run_type']:<5} {r['name']:<22} {ms(r):6.1f} ms{extra}{err}")
        for k in sorted(kids[r["id"]], key=lambda x: x["dotted_order"]):
            walk(k, depth + 1)
    walk(root, 1)


def costs():
    runs = load()
    table = defaultdict(lambda: {"traces": 0, "llm_calls": 0, "tool_errors": 0, "in": 0, "out": 0, "usd": 0.0})
    trace_cfg = {r["trace_id"]: (r.get("extra") or {}).get("metadata", {}).get("config", "?") +
                 (" (buggy)" if "buggy" in (r.get("tags") or []) else "") for r in roots(runs)}
    for r in runs.values():
        cfg = trace_cfg.get(r.get("trace_id"))
        if cfg is None:
            continue
        row = table[cfg]
        if r.get("name") == "handle_ticket":
            row["traces"] += 1
        if r["run_type"] == "llm":
            tin, tout = usage(r)
            p = PRICES.get(model_of(r), (0, 0))
            row["llm_calls"] += 1
            row["in"] += tin
            row["out"] += tout
            row["usd"] += tin / 1e6 * p[0] + tout / 1e6 * p[1]
        if r["run_type"] == "tool" and r.get("error"):
            row["tool_errors"] += 1
    print(f"{'config':<12} {'traces':>6} {'LLM calls':>9} {'tool errors':>11} {'input tok':>9} {'output tok':>10} {'cost USD':>10} {'USD / 1k tickets':>16}")
    for cfg, r in sorted(table.items()):
        print(f"{cfg:<12} {r['traces']:>6} {r['llm_calls']:>9} {r['tool_errors']:>11} {r['in']:>9} {r['out']:>10} {r['usd']:>10.5f} {r['usd'] / max(1, r['traces']) * 1000:>16.2f}")


if __name__ == "__main__":
    if sys.argv[1:2] == ["tree"]:
        tree(int(sys.argv[2]) if len(sys.argv) > 2 else 1)
    else:
        costs()
