"""hypercare_report.py: hypercare summary and the exit decision.

Inputs: incidents CSV (severity, opened, acknowledged, resolved) and a daily KPI CSV (expedited_requests, decided_within_24h).
SLA (support model): Sev1 acknowledge 15 min / resolve 4 h; Sev2 30 min / 1 day; Sev3 1 business day / 5 days; Sev4 5 days / 10 days.
Exit rules: no Sev1 in the last 7 days; no open Sev1/Sev2; the KPI at or above target for the last 5 days in a row.
Usage:  python tools/hypercare_report.py hypercare/incidents.csv hypercare/daily_kpi.csv 0.80 2027-07-04 hypercare/hypercare_report.md
"""
import csv
import sys
from datetime import datetime, timedelta
from pathlib import Path

SLA = {"Sev1": (15, 240), "Sev2": (30, 1440), "Sev3": (1440, 7200), "Sev4": (7200, 14400)}


def minutes(a, b):
    return (datetime.fromisoformat(b) - datetime.fromisoformat(a)).total_seconds() / 60


def report(inc_path, kpi_path, target, as_of):
    inc = [i for i in csv.DictReader(open(inc_path, encoding="utf-8", newline="")) if i["opened"][:10] <= as_of]
    days = [d for d in csv.DictReader(open(kpi_path, encoding="utf-8", newline="")) if d["date"] <= as_of]
    for i in inc:                                    # not yet resolved as of the report date
        if i["resolved"] and i["resolved"][:10] > as_of:
            i["resolved"] = ""
    by = {}
    breaches = []
    for i in inc:
        a, r = minutes(i["opened"], i["acknowledged"]), minutes(i["opened"], i["resolved"]) if i["resolved"] else None
        s = by.setdefault(i["severity"], {"count": 0, "ack": [], "res": []})
        s["count"] += 1
        s["ack"].append(a)
        if r is not None:
            s["res"].append(r)
        ack_sla, res_sla = SLA[i["severity"]]
        if a > ack_sla or (r is not None and r > res_sla):
            breaches.append(i["id"])
    summary = {k: {"count": v["count"], "mtta_min": round(sum(v["ack"]) / len(v["ack"])), "mttr_h": round(sum(v["res"]) / len(v["res"]) / 60, 1)} for k, v in sorted(by.items())}
    cutoff = (datetime.fromisoformat(as_of) - timedelta(days=7)).isoformat()
    recent_sev1 = [i["id"] for i in inc if i["severity"] == "Sev1" and i["opened"] >= cutoff]
    open_major = [i["id"] for i in inc if i["severity"] in ("Sev1", "Sev2") and not i["resolved"]]
    pct = [int(d["decided_within_24h"]) / int(d["expedited_requests"]) for d in days]
    streak = 0
    for p in reversed(pct):
        if p < float(target):
            break
        streak += 1
    checks = {"no Sev1 in the last 7 days": not recent_sev1, "no open Sev1/Sev2": not open_major, f"KPI at or above {target} for 5 days": streak >= 5}
    return {"summary": summary, "breaches": breaches, "pct": [round(p, 3) for p in pct], "streak": streak, "checks": checks, "exit": all(checks.values())}


def markdown(r, as_of):
    L = [f"# Hypercare report as of {as_of} (generated)", "", "| Severity | Incidents | Mean time to acknowledge | Mean time to resolve |", "|---|---|---|---|"]
    L += [f"| {k} | {v['count']} | {v['mtta_min']} min | {v['mttr_h']} h |" for k, v in r["summary"].items()]
    L += ["", "SLA breaches: " + (", ".join(r["breaches"]) or "none"), "", "Expedited decisions within 24 hours, daily: " + ", ".join(f"{p:.0%}" for p in r["pct"]), "",
          "## Exit checks"] + [f"- {'met' if ok else 'NOT met'}: {k}" for k, ok in r["checks"].items()]
    L += ["", "**Hypercare exit: " + ("GO" if r["exit"] else "NO-GO") + "**"]
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    r = report(*sys.argv[1:5])
    text = markdown(r, sys.argv[4])
    Path(sys.argv[5]).write_text(text, encoding="utf-8")
    print(text)
