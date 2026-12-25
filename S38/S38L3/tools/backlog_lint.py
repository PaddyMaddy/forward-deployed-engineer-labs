"""backlog_lint.py: check a backlog CSV before importing it into Jira (System > External system import > CSV).

Checks: unique Work item IDs; Work type is Epic, Story, Task, Bug or Subtask; every Parent exists and comes earlier in the
file (Jira's rule for parent links in CSV import); stories read "As ..., I want ..., so that ..." and have acceptance
criteria in Given / When / Then; story points are 1, 2, 3, 5, 8 or 13, and stories above 8 should be split.
Usage:  python tools/backlog_lint.py backlog/claimpilot_backlog.csv
"""
import csv
import re
import sys

TYPES = {"Epic", "Story", "Task", "Bug", "Subtask"}
FIB = {1, 2, 3, 5, 8, 13}


def lint(path):
    with open(path, encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh))
    seen, problems, epics = {}, [], {}
    for r in rows:
        wid, wt = r["Work item ID"], r["Work type"]
        if wid in seen:
            problems.append(f"{wid}: Work item ID used twice")
        if wt not in TYPES:
            problems.append(f"{wid}: Work type '{wt}' is not a Jira work type")
        if r["Parent"] and r["Parent"] not in seen:
            problems.append(f"{wid}: Parent {r['Parent']} is missing or comes later in the file")
        if wt == "Story":
            d = r["Description"]
            if not re.match(r"As .+, I want .+, so that .+", d):
                problems.append(f"{wid} '{r['Summary']}': not in 'As ..., I want ..., so that ...' form")
            if not re.search(r"Given .+ When .+ Then .+", d):
                problems.append(f"{wid} '{r['Summary']}': no Given / When / Then acceptance criterion")
            pts = int(r["Story point estimate"] or 0)
            if pts not in FIB:
                problems.append(f"{wid}: story points {pts} not in 1, 2, 3, 5, 8, 13")
            elif pts > 8:
                problems.append(f"{wid}: {pts} points - split the story")
            if r["Parent"]:
                epics.setdefault(seen.get(r["Parent"], r["Parent"]), []).append(pts)
        seen[wid] = r["Summary"]
    return problems, {k: (len(v), sum(v)) for k, v in epics.items()}


if __name__ == "__main__":
    problems, epics = lint(sys.argv[1])
    for name, (n, pts) in epics.items():
        print(f"  {name:<34} {n:>2} stories {pts:>3} points")
    print(f"{sum(n for n, _ in epics.values())} stories, {sum(p for _, p in epics.values())} points: " + ("ready to import" if not problems else f"{len(problems)} problem(s)"))
    for p in problems:
        print("  -", p)
    sys.exit(1 if problems else 0)
