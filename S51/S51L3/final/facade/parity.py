"""Parity report from the shadow log: python facade/parity.py [parity/parity.jsonl]  (exit 1 below the 99% gate)."""
from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

GATE = 0.99


def report(path: Path) -> dict:
    rows = [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines() if x.strip()]
    fields = Counter(k for r in rows for k in r["diff"])
    rate = sum(r["match"] for r in rows) / len(rows) if rows else 0.0
    examples = [f"{r['claim_no']}: {r['diff']}" for r in rows if not r["match"]][:3]
    return {"compared": len(rows), "parity": round(rate, 4), "mismatched_fields": dict(fields), "examples": examples, "gate": GATE, "pass": rate >= GATE}


if __name__ == "__main__":
    out = report(Path(sys.argv[1] if len(sys.argv) > 1 else "parity/parity.jsonl"))
    print(json.dumps(out, indent=1))
    sys.exit(0 if out["pass"] else 1)
