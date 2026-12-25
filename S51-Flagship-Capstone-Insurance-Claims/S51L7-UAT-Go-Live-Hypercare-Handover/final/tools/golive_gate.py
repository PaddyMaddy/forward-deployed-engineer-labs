"""Go/no-go gate: python tools/golive_gate.py   (exit 0 GO, 1 NO-GO). Reads UAT results, defects, the eval report,
the shadow parity report and the go-live checklist; every rule is from the SOW and the AI spec."""
from __future__ import annotations

import csv
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RULES = {"uat_pass_rate": 0.95, "open_p1": 0, "open_p2": 0, "parity": 0.99}


def rows(p: str) -> list[dict]:
    return list(csv.DictReader((ROOT / p).open(encoding="utf-8")))


def evaluate(accepted: set[str] | None = None) -> tuple[str, list[str], dict]:
    accepted = accepted or set()
    uat = rows("uat/results.csv")
    defects = [d for d in rows("uat/defects.csv") if d["status"] == "open" and d["id"] not in accepted]
    rate = sum(r["result"] == "pass" or r["defect"] in accepted for r in uat) / len(uat)
    if not (ROOT / "evals" / "report.json").exists():
        subprocess.run([sys.executable, str(ROOT / "evals" / "run_evals.py")], check=False, capture_output=True)
    ev = json.loads((ROOT / "evals" / "report.json").read_text(encoding="utf-8"))
    parity_file = ROOT / "parity" / "parity.jsonl"
    log = [json.loads(x) for x in parity_file.read_text().splitlines() if x.strip()] if parity_file.exists() else []
    parity = sum(r["match"] for r in log) / len(log) if log else 0.0
    cells = [[c.strip() for c in line.strip("|").split("|")] for line in (ROOT / "golive" / "checklist.md").read_text(encoding="utf-8").splitlines()
             if re.match(r"^\| \d+ \|", line)]
    todo = [c[1] for c in cells if c[3].lower() != "done"]
    facts = {"uat_pass_rate": round(rate, 3), "open_p1": sum(d["severity"] == "P1" for d in defects), "open_p2": sum(d["severity"] == "P2" for d in defects),
             "open_p3": sum(d["severity"] == "P3" for d in defects), "eval_failed": ev["failed"], "parity": round(parity, 4), "checklist_open": todo}
    reasons = []
    if rate < RULES["uat_pass_rate"]:
        reasons.append(f"UAT pass rate {rate:.0%} < {RULES['uat_pass_rate']:.0%}")
    for sev in ("p1", "p2"):
        if facts[f"open_{sev}"] > RULES[f"open_{sev}"]:
            reasons.append(f"{facts[f'open_{sev}']} open {sev.upper()} defect(s): " + ", ".join(d["id"] for d in defects if d["severity"] == sev.upper()))
    if ev["failed"]:
        reasons.append("eval thresholds failed: " + "; ".join(ev["failed"]))
    if parity < RULES["parity"]:
        reasons.append(f"shadow parity {parity:.2%} < {RULES['parity']:.0%} (run scripts/replay_traffic.py shadow)")
    if todo:
        reasons.append("checklist items not done: " + ", ".join(todo))
    return ("GO" if not reasons else "NO-GO"), reasons, facts


if __name__ == "__main__":
    acc = set(sys.argv[sys.argv.index("--accept") + 1].split(",")) if "--accept" in sys.argv else set()
    decision, reasons, facts = evaluate(acc)
    print(json.dumps(facts))
    print(decision + ("" if not reasons else ":\n  - " + "\n  - ".join(reasons)))
    sys.exit(0 if decision == "GO" else 1)
