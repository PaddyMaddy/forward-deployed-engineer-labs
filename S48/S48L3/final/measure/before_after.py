"""Before-vs-after: manual baseline (time-and-motion sample) vs the pilot's audit trail.

python measure/before_after.py [audit/pilot-audit.jsonl]   -> prints the table and writes measure/report.md
Measured from the audit trail: touchless rate, first-pass yield, exceptions by queue, duplicates caught, retries.
Estimated (assumptions in config/measure.json): effort and cost per invoice.
"""
from __future__ import annotations

import csv
import json
import sys
from collections import Counter
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from app.audit import AuditLog  # noqa: E402


def baseline() -> dict:
    rows = list(csv.DictReader((ROOT / "data" / "baseline_manual.csv").open(encoding="utf-8")))
    n = len(rows)
    cyc = [(date.fromisoformat(r["posted"]) - date.fromisoformat(r["received"])).days for r in rows]
    return {"invoices": n, "touchless_rate": 0.0, "minutes_per_invoice": round(sum(float(r["handling_minutes"]) for r in rows) / n, 1),
            "errors_after_posting": round(sum(int(r["error_after_posting"]) for r in rows) / n, 3),
            "avg_cycle_days": round(sum(cyc) / n, 1), "late_fees_usd": sum(int(r["late_fee_usd"]) for r in rows)}


def pilot(path: Path, cfg: dict) -> dict:
    if not path.exists() or not path.read_text(encoding="utf-8").strip():
        raise SystemExit(f"{path} is empty: run measure/run_pilot.py first")
    log = AuditLog(path)
    ok, bad = log.verify()
    if not ok:
        raise SystemExit(f"audit trail broken at record {bad}: refusing to report")
    recs = log.records()
    received = {r["invoice"] for r in recs if r["event"] == "received"}
    posted = {r["invoice"]: r["actor"] for r in recs if r["event"] == "posted"}
    corrected = {r["invoice"] for r in recs if r["event"] == "corrected"}
    rejected = {r["invoice"] for r in recs if r["event"] == "rejected"}
    routed = Counter(r["data"]["queue"] for r in recs if r["event"] == "routed")
    touchless = sum(1 for a in posted.values() if a == "touchless")
    reviewed = len({r["invoice"] for r in recs if r["event"] in ("corrected", "approved", "rejected")})
    minutes = (reviewed - len(rejected)) * cfg["minutes_per_review"] + len(rejected) * cfg["minutes_per_rejection"] \
        + routed.get("dead-letter", 0) * cfg["minutes_per_dead_letter"]
    n = len(received)
    return {"invoices": n, "touchless_rate": round(touchless / n, 3), "first_pass_yield": round((len(posted) - len(corrected & set(posted))) / n, 3),
            "posted": len(posted), "rejected_or_handed_over": len(rejected), "exceptions_by_queue": dict(routed),
            "duplicates_caught": routed.get("duplicates", 0), "sap_retries": sum(1 for r in recs if r["event"] == "retry"),
            "minutes_per_invoice": round(minutes / n, 1), "audit_records": len(recs), "audit_chain": "verified"}


def main(path: str | None = None) -> dict:
    cfg = json.loads((ROOT / "config" / "measure.json").read_text(encoding="utf-8"))
    b, p = baseline(), pilot(Path(path or ROOT / "audit" / "pilot-audit.jsonl"), cfg)
    hours_saved = (b["minutes_per_invoice"] - p["minutes_per_invoice"]) * cfg["invoices_per_month"] / 60
    cost_b = b["minutes_per_invoice"] / 60 * cfg["loaded_cost_usd_per_hour"]
    cost_p = p["minutes_per_invoice"] / 60 * cfg["loaded_cost_usd_per_hour"]
    lines = ["| Measure | Before (manual) | After (pilot) | Source |", "|---|---|---|---|",
             f"| Invoices in sample | {b['invoices']} | {p['invoices']} | baseline CSV / audit trail |",
             f"| Touchless rate | {b['touchless_rate']:.0%} | {p['touchless_rate']:.0%} | measured |",
             f"| Effort per invoice (min) | {b['minutes_per_invoice']} | {p['minutes_per_invoice']} | baseline measured / pilot estimated |",
             f"| Cost per invoice (USD) | {cost_b:.2f} | {cost_p:.2f} | estimated (loaded cost USD {cfg['loaded_cost_usd_per_hour']}/h) |",
             f"| Errors found after posting | {b['errors_after_posting']:.1%} | not yet known | baseline measured; pilot needs a 30-day follow-up |",
             f"| Duplicates caught before posting | - | {p['duplicates_caught']} | measured |",
             f"| SAP retries absorbed | - | {p['sap_retries']} | measured |"]
    report = "\n".join(["# Invoice AI pilot: before vs after", "", *lines, "",
                        f"Exceptions by queue: {json.dumps(p['exceptions_by_queue'])}",
                        f"Estimated hours saved per month at {cfg['invoices_per_month']} invoices: {hours_saved:,.0f}",
                        f"Audit trail: {p['audit_records']} records, chain {p['audit_chain']}."])
    (ROOT / "measure" / "report.md").write_text(report + "\n", encoding="utf-8")
    print(report)
    return {"before": b, "after": p, "hours_saved_per_month": round(hours_saved)}


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else None)
