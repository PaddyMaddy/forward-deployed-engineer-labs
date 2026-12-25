"""Roll back to an earlier release, but only to one that passes the smoke eval, and record who did it and why.

    python rollback.py --to v42 --by Paddy --reason "INC-2026-1130: retrieval quality drop after v43"
In production the same switch is a deployment-slot swap, a Kubernetes `kubectl rollout undo`, or moving a
feature-flag / config alias; the gate (smoke eval first) and the audit record are what matter.
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

from smoke_eval import evaluate

HERE = Path(__file__).parent


def rollback(to: str, by: str, reason: str) -> dict:
    path = HERE / "releases.json"
    reg = json.loads(path.read_text())
    if to not in reg["releases"]:
        raise SystemExit(f"unknown release {to}")
    frm = reg["current"]
    check = evaluate(to)
    if not check["passed"]:
        raise SystemExit(f"refusing to roll back to {to}: smoke eval hit rate {check['hit_rate']:.0%}")
    reg["current"] = to
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(reg, indent=1) + "\n")
    tmp.replace(path)                                     # atomic switch
    entry = {"time_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "action": "rollback", "from": frm,
             "to": to, "by": by, "reason": reason, "smoke_eval_hit_rate": check["hit_rate"]}
    with (HERE / "incident" / "audit.jsonl").open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(entry) + "\n")
    return entry


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--to", required=True)
    ap.add_argument("--by", required=True)
    ap.add_argument("--reason", required=True)
    a = ap.parse_args()
    e = rollback(a.to, a.by, a.reason)
    print(f"rolled back {e['from']} -> {e['to']} (smoke eval {e['smoke_eval_hit_rate']:.0%}); audit entry written")
    sys.exit(0)
