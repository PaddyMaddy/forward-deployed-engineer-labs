"""sprint_sim.py: replay a sprint's daily events (done, blocked, unblocked, added, removed) against the plan.

Prints the burndown, blocked days, scope change, done and carried-over items; writes a Markdown report with a Mermaid
burndown for the sprint review.
Usage:  python tools/sprint_sim.py final/sprint3_plan.csv kit/sprint3_events.csv "CP Sprint 3" final/sprint3_report.md
"""
import csv
import sys
from pathlib import Path


def simulate(plan_path, events_path, days=10):
    items = {r["key"]: {"summary": r["summary"], "points": int(r["points"]), "done": None, "added": False}
             for r in csv.DictReader(open(plan_path, encoding="utf-8", newline=""))}
    committed = sum(i["points"] for i in items.values())
    events = list(csv.DictReader(open(events_path, encoding="utf-8", newline="")))
    blocked, blocked_days, remaining = {}, {}, [committed]
    for day in range(1, days + 1):
        for e in (e for e in events if int(e["day"]) == day):
            k = e["key"]
            if e["type"] == "added":
                items[k] = {"summary": e["note"], "points": int(e["points"]), "done": None, "added": True}
            elif e["type"] == "removed":
                items.pop(k)
            elif e["type"] == "done":
                items[k]["done"] = day
            elif e["type"] == "blocked":
                blocked[k] = day
            elif e["type"] == "unblocked":
                blocked_days[k] = blocked_days.get(k, 0) + day - blocked.pop(k)
        remaining.append(sum(i["points"] for i in items.values() if i["done"] is None))
    for k, start in blocked.items():
        blocked_days[k] = blocked_days.get(k, 0) + days + 1 - start
    done = sum(i["points"] for i in items.values() if i["done"])
    return {"committed": committed, "added": sum(i["points"] for i in items.values() if i["added"]), "done": done,
            "done_committed": sum(i["points"] for i in items.values() if i["done"] and not i["added"]),
            "carry_over": [(k, i["summary"], i["points"]) for k, i in items.items() if i["done"] is None],
            "blocked_days": blocked_days, "remaining": remaining}


def report(name, r):
    pct = round(100 * r["done_committed"] / r["committed"], 1)
    L = [f"# {name}: sprint report (generated)", "",
         f"- Committed {r['committed']} points; added during the sprint {r['added']}; done {r['done']} (velocity)",
         f"- Done of committed: {r['done_committed']} ({pct}%)",
         "- Blocked: " + (", ".join(f"{k} {d} day(s)" for k, d in r["blocked_days"].items()) or "none"),
         "- Carried over: " + (", ".join(f"{k} {s} ({p})" for k, s, p in r["carry_over"]) or "none"), "",
         "```mermaid", "xychart", f'    title "{name} burndown (story points)"',
         f"    x-axis [{', '.join(f'D{i}' for i in range(len(r['remaining'])))}]",
         f'    y-axis "Points remaining" 0 --> {max(r["remaining"])}', f"    line [{', '.join(str(v) for v in r['remaining'])}]", "```"]
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    r = simulate(sys.argv[1], sys.argv[2])
    text = report(sys.argv[3], r)
    Path(sys.argv[4]).write_text(text, encoding="utf-8")
    print(text.split("```")[0].strip())
    print("burndown:", r["remaining"])
