"""Smoke eval for a release: does retrieval still find the right article for the golden questions?

    python smoke_eval.py --release v43
Exit code 1 when the hit rate is below the gate (0.9), so a pipeline or rollback script can use it.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from rag import answer, load_kb

HERE = Path(__file__).parent
GATE = 0.9


def evaluate(release: str) -> dict:
    cfg = json.loads((HERE / "releases.json").read_text())["releases"][release]
    kb, rows = load_kb(), [json.loads(l) for l in (HERE / "golden.jsonl").read_text().splitlines() if l.strip()]
    results = []
    for r in rows:
        a = answer(kb, r["q"], cfg)
        results.append({"q": r["q"], "expect": r["expect"], "got": a["sources"][:1], "hit": r["expect"] in a["sources"][:1],
                        "idk": not a["sources"]})
    hits = sum(x["hit"] for x in results)
    return {"release": release, "hit_rate": hits / len(results), "idk_rate": sum(x["idk"] for x in results) / len(results),
            "passed": hits / len(results) >= GATE, "results": results}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--release", required=True)
    r = evaluate(ap.parse_args().release)
    for x in r["results"]:
        print(f"  {'HIT ' if x['hit'] else 'MISS'} {x['q'][:48]:<48} expected {x['expect']} got {x['got'] or 'I do not know'}")
    print(f"{r['release']}: hit rate {r['hit_rate']:.0%}, 'I don't know' {r['idk_rate']:.0%} -> {'PASS' if r['passed'] else 'FAIL'} (gate {GATE:.0%})")
    sys.exit(0 if r["passed"] else 1)
