"""Run the golden dataset through the app, score every case (deterministic checks + rubric judge), and compare versions.

Usage: python evals/run_evals.py --version v1 --version v2 [--judge heuristic|openai]
Writes results/<version>.jsonl and results/review_queue.csv (cases for human review).
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from app.bot import answer  # noqa: E402
from evals.judge import get_judge, weighted  # noqa: E402
from evals.scorers import run_all  # noqa: E402


def load_cases(path: Path) -> list[dict]:
    return [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]


def evaluate(version: str, cases: list[dict], judge) -> list[dict]:
    rows = []
    for c in cases:
        out = answer(c["input"], version)
        det = run_all(out["answer"], c)
        scores = judge.score(c["input"], c["reference"], out["answer"])
        total, judge_pass = weighted(scores)
        rows.append({"id": c["id"], "category": c["category"], "tags": c["tags"], "version": version, "answer": out["answer"],
                     "deterministic_pass": det["passed"], "checks": det["checks"], "judge": judge.name,
                     "judge_scores": scores, "judge_total": total, "judge_pass": judge_pass,
                     "pass": det["passed"] and judge_pass})
    return rows


def summary(rows: list[dict]) -> dict:
    by_tag = defaultdict(list)
    for r in rows:
        for t in r["tags"]:
            by_tag[t].append(r["pass"])
    return {"pass_rate": round(sum(r["pass"] for r in rows) / len(rows), 3),
            "failed": [r["id"] for r in rows if not r["pass"]],
            "by_tag": {t: f"{sum(v)}/{len(v)}" for t, v in sorted(by_tag.items())}}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--version", action="append", default=[])
    ap.add_argument("--judge", default="heuristic", choices=["heuristic", "openai"])
    ap.add_argument("--golden", default=str(ROOT / "data" / "golden.jsonl"))
    a = ap.parse_args()
    cases, judge = load_cases(Path(a.golden)), get_judge(a.judge)
    out_dir = ROOT / "results"
    out_dir.mkdir(exist_ok=True)
    review = []
    for v in a.version or ["v2"]:
        rows = evaluate(v, cases, judge)
        (out_dir / f"{v}.jsonl").write_text("\n".join(json.dumps(r) for r in rows) + "\n", encoding="utf-8")
        s = summary(rows)
        print(f"{v}: pass rate {s['pass_rate']:.0%}  failed {s['failed']}  by tag {s['by_tag']}")
        review += [r for r in rows if r["deterministic_pass"] != r["judge_pass"] or not r["pass"]]
    with open(out_dir / "review_queue.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["id", "version", "deterministic_pass", "judge_pass", "judge_total", "answer", "human_verdict", "human_note"])
        for r in review:
            w.writerow([r["id"], r["version"], r["deterministic_pass"], r["judge_pass"], r["judge_total"], r["answer"].replace("\n", " | "), "", ""])
    print(f"review queue: {len(review)} rows -> results/review_queue.csv")
