"""status_report.py: build the weekly status report from the project's own files (no hand-typed numbers).

RAG rules: schedule Red if a milestone forecast slips more than 5 business days, Amber if it slips at all; scope Amber
if a change request has waited more than 5 days for a decision or an approved change moved a date; risk Red for an
open risk scoring 20 or more, Amber for 15 or more. Overall = the worst of the three.
Usage:  python tools/status_report.py 2027-02-05 data change decisions status/weekly_status_2027-02-05.md
"""
import csv
import json
import sys
from datetime import date, timedelta
from pathlib import Path

ORDER = ["Green", "Amber", "Red"]


def rows(path):
    with open(path, encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def usd(x):
    """US dollars with thousands separators: 5000 -> $5,000."""
    return f"${int(float(x)):,}"


def business_days(a, b):
    a, b = date.fromisoformat(a), date.fromisoformat(b)
    sign = 1 if b >= a else -1
    n, d = 0, a
    while d != b:
        d += timedelta(days=sign)
        n += d.weekday() < 5
    return sign * n


def build(week, data, change, decisions):
    ms, raid, crs, decs = rows(Path(data) / "milestones.csv"), rows(Path(data) / "raid_log.csv"), rows(Path(change) / "change_requests.csv"), rows(Path(decisions) / "decision_log.csv")
    sprint = json.loads((Path(data) / "sprint.json").read_text(encoding="utf-8"))
    slips = [(m["id"], m["milestone"], business_days(m["baseline"], m["forecast"])) for m in ms if m["status"] != "Done"]
    worst = max((s[2] for s in slips), default=0)
    schedule = "Red" if worst > 5 else "Amber" if worst > 0 else "Green"
    pending = [c for c in crs if c["status"] == "Pending decision"]
    old = [c for c in pending if (date.fromisoformat(week) - date.fromisoformat(c["raised_on"])).days > 5]
    scope = "Amber" if old or any(c["status"] == "Approved" and float(c["schedule_impact_days"]) > 0 for c in crs) else "Green"
    risks = sorted(((int(r["probability"]) * int(r["impact"]), r) for r in raid if r["type"] == "Risk" and r["status"] != "Closed"), key=lambda x: -x[0])
    top = risks[0][0] if risks else 0
    risk = "Red" if top >= 20 else "Amber" if top >= 15 else "Green"
    overall = max((schedule, scope, risk), key=ORDER.index)
    overdue = [r for r in raid if r["status"] != "Closed" and r["due"] and r["due"] < week]
    this_week = [d for d in decs if (date.fromisoformat(week) - date.fromisoformat(d["date"])).days < 7]
    L = [f"# ClaimPilot weekly status: week ending {week}", "", f"**Overall: {overall}** (schedule {schedule}, scope {scope}, risk {risk})", "",
         f"## Sprint", f"{sprint['name']}: {sprint['done']} of {sprint['committed']} committed points done; velocity {sprint['velocity']}. Goal: {sprint['goal']}.", "",
         "## Milestones", "| Id | Milestone | Baseline | Forecast | Slip (business days) |", "|---|---|---|---|---|"]
    L += [f"| {m['id']} | {m['milestone']} | {m['baseline']} | {m['forecast']} | {business_days(m['baseline'], m['forecast']) if m['status'] != 'Done' else 'done'} |" for m in ms]
    L += ["", "## Decisions this week"] + [f"- {d['id']} ({d['date']}): {d['decision']} - {d['by']}" for d in this_week]
    L += ["", "## Change requests"] + [f"- {c['id']} {c['title']}: {c['status']}" + (f" ({c['decision']})" if c["decision"] else "") for c in crs]
    L += ["", "## Top risks"] + [f"- {r['id']} {r['title']} (score {s}) - {r['owner']}: {r['response']}" for s, r in risks[:3]]
    L += ["", "## Asks of CMH"]
    L += [f"- Decide {c['id']} ({c['title']}): impact {c['effort_days']} days, {usd(c['cost_usd'])}, {c['schedule_impact_days']} days to the schedule unless traded" for c in pending]
    L += [f"- Close {r['id']} {r['title']} (due {r['due']}, {r['owner']})" for r in overdue]
    return "\n".join(L) + "\n", {"overall": overall, "schedule": schedule, "scope": scope, "risk": risk, "overdue": [r["id"] for r in overdue], "pending": [c["id"] for c in pending]}


if __name__ == "__main__":
    text, rag = build(*sys.argv[1:5])
    Path(sys.argv[5]).parent.mkdir(parents=True, exist_ok=True)
    Path(sys.argv[5]).write_text(text, encoding="utf-8")
    print(text)
