"""Run golden + adversarial cases for one prompt version and store per-case results (deterministic checks only:
fast, free and exact, so they can run on every pull request). Usage: python evals/run_suite.py --version v2
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from app.bot import answer  # noqa: E402
from evals.classify import classify  # noqa: E402
from evals.scorers import run_all  # noqa: E402

SUITES = {"golden": ROOT / "data" / "golden.jsonl", "adversarial": ROOT / "data" / "adversarial.jsonl"}


def run(version: str) -> dict:
    results = {}
    for suite, path in SUITES.items():
        for line in path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            case = json.loads(line)
            det = run_all(answer(case["input"], version)["answer"], case)
            results[case["id"]] = {"suite": suite, "tags": case["tags"], "pass": det["passed"],
                                   "failure_class": None if det["passed"] else classify(case, det["checks"]), "checks": det["checks"]}
    return {"version": version, "results": results}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--version", required=True)
    ap.add_argument("--out", help="default results/<version>.json")
    a = ap.parse_args()
    res = run(a.version)
    out = Path(a.out or ROOT / "results" / f"{a.version}.json")
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(res, indent=1), encoding="utf-8")
    failed = {k: v["failure_class"] for k, v in res["results"].items() if not v["pass"]}
    print(f"{a.version}: {len(res['results']) - len(failed)}/{len(res['results'])} passed; failures {failed}")
