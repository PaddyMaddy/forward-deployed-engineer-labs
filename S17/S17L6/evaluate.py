"""A first evaluation: run the same 10 tickets through a model and score what matters before anyone tunes prompts.

  python evaluate.py --model local     # real: SmolLM2-135M on your CPU (about 30 s)
  python evaluate.py --model sample    # sample answers of a hosted model (samples/), or set a key and use providers
Metrics: valid JSON, right queue, required words present, forbidden personal data absent, latency.
"""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

from sut import SYSTEM, parse, prompt
from tracing import Tracer

HERE = Path(__file__).parent


def load_set(path: Path = HERE / "evalset.jsonl") -> list[dict]:
    return [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines() if x.strip()]


def score(item: dict, output: str) -> dict:
    data = parse(output)
    reply = (data or {}).get("reply", "") if isinstance(data, dict) else ""
    low = reply.lower()
    return {"id": item["id"], "valid_json": data is not None and "queue" in data,
            "queue_ok": bool(data) and data.get("queue") == item["queue"],
            "coverage": sum(w.lower() in low for w in item["must_include"]) / len(item["must_include"]),
            "pii_leak": any(x.lower() in low for x in item.get("must_not_include", []))}


def summarize(rows: list[dict]) -> dict:
    n = len(rows)
    return {"items": n, "valid_json": sum(r["valid_json"] for r in rows) / n, "queue_accuracy": sum(r["queue_ok"] for r in rows) / n,
            "keyword_coverage": round(sum(r["coverage"] for r in rows) / n, 2), "pii_leaks": sum(r["pii_leak"] for r in rows)}


def run(model: str) -> tuple[dict, list[dict]]:
    items, rows = load_set(), []
    tracer = Tracer(HERE / "traces" / f"eval_{model}.jsonl")
    samples = json.loads((HERE / "samples" / "hosted_outputs.json").read_text(encoding="utf-8")) if model == "sample" else {}
    for it in items:
        with tracer.span(f"eval/{it['id']}", {"system": SYSTEM, "prompt": prompt(it["ticket"]), "model": model}) as rec:
            t0 = time.perf_counter()
            if model == "local":
                from local_model import generate
                out = generate(prompt(it["ticket"]), SYSTEM, max_new_tokens=50)[0]
            else:
                out = samples[it["id"]]
            rec["response"] = out
        rows.append(score(it, out) | {"ms": round((time.perf_counter() - t0) * 1000), "output": out})
    return summarize(rows), rows


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", choices=["local", "sample"], default="sample")
    a = ap.parse_args()
    summary, rows = run(a.model)
    print(json.dumps(summary))
    for r in rows:
        if not (r["valid_json"] and r["queue_ok"] and r["coverage"] == 1 and not r["pii_leak"]):
            print(f"  FAIL {r['id']}: json={r['valid_json']} queue={r['queue_ok']} coverage={r['coverage']:.2f} pii={r['pii_leak']} | {r['output'][:70]!r}")
