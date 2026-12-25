"""Evals for the assistant: right route, and every required fact in the answer. Run before every change.

    python -m assistant.evals
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from .graph import ask, build

CASES = Path(__file__).with_name("evals.jsonl")


def run() -> tuple[int, int, list[str]]:
    graph, fails, cases = build(), [], [json.loads(l) for l in CASES.read_text().splitlines() if l.strip()]
    for c in cases:
        r = ask(c["q"], graph)
        missing = [m for m in c["must"] if m.lower() not in r["answer"].lower()]
        ok = r["intent"] == c["intent"] and not missing
        print(f"{'PASS' if ok else 'FAIL'}  [{r['intent']:<16}] {c['q']}" + ("" if ok else f"  (expected {c['intent']}, missing {missing})"))
        if not ok:
            fails.append(c["q"])
    return len(cases) - len(fails), len(cases), fails


if __name__ == "__main__":
    passed, total, _ = run()
    print(f"{passed}/{total} passed")
    sys.exit(0 if passed == total else 1)
