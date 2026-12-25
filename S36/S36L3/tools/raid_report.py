"""raid_report.py: summarize a RAID log (risks, assumptions, issues, dependencies) for a status meeting.

Risk score = probability x impact (1-5 each). Lists: open items by type, top risks, overdue items as of a date,
items without an owner or due date, and dependencies due after a milestone they block.
Usage:  python tools/raid_report.py raid/raid_log.csv 2026-12-23 [milestone_date]
"""
import csv
import sys
from datetime import date


def load(path):
    with open(path, encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def report(path, as_of, milestone=None):
    rows = load(path)
    today = date.fromisoformat(as_of)
    out = {"counts": {}, "top_risks": [], "overdue": [], "incomplete": [], "late_dependencies": []}
    for r in rows:
        key = (r["type"], r["status"])
        out["counts"][key] = out["counts"].get(key, 0) + 1
        if not r["owner"].strip() or not r["due"].strip():
            out["incomplete"].append(r["id"])
        if r["status"] != "Closed" and r["due"] and date.fromisoformat(r["due"]) < today:
            out["overdue"].append((r["id"], r["due"], r["owner"]))
        if milestone and r["type"] == "Dependency" and r["status"] != "Closed" and date.fromisoformat(r["due"]) > date.fromisoformat(milestone):
            out["late_dependencies"].append((r["id"], r["due"]))
    risks = [(int(r["probability"]) * int(r["impact"]), r["id"], r["title"], r["owner"]) for r in rows if r["type"] == "Risk" and r["status"] != "Closed"]
    out["top_risks"] = sorted(risks, key=lambda x: (-x[0], x[1]))[:5]
    return out


def text(out, as_of):
    L = [f"RAID summary as of {as_of}"]
    for t in ("Risk", "Assumption", "Issue", "Dependency"):
        counts = {s: n for (tt, s), n in out["counts"].items() if tt == t}
        plural = {"Risk": "Risks", "Assumption": "Assumptions", "Issue": "Issues", "Dependency": "Dependencies"}[t]
        L.append(f"  {plural:<13}" + (", ".join(f"{s} {n}" for s, n in sorted(counts.items())) or "none"))
    L.append("Top risks (probability x impact):")
    L += [f"  {score:>2}  {rid} {title} - {owner}" for score, rid, title, owner in out["top_risks"]]
    L.append("Overdue: " + (", ".join(f"{i} (due {d}, {o})" for i, d, o in out["overdue"]) or "none"))
    L.append("Missing owner or due date: " + (", ".join(out["incomplete"]) or "none"))
    if out["late_dependencies"]:
        L.append("Dependencies due after the milestone: " + ", ".join(f"{i} ({d})" for i, d in out["late_dependencies"]))
    return "\n".join(L)


if __name__ == "__main__":
    as_of = sys.argv[2]
    milestone = sys.argv[3] if len(sys.argv) > 3 else None
    print(text(report(sys.argv[1], as_of, milestone), as_of))
