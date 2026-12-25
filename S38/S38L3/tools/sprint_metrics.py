"""sprint_metrics.py: velocity, completion and burndown from a Jira (or GitHub Projects) sprint export.

Input: export CSV (Issue key, Summary, Story point estimate, Status, Resolved, Labels; label "stretch" = not committed)
and sprint.json (name, working days). Writes <out>.md with a Mermaid burndown (ideal vs actual) and prints the summary.
Usage:  python tools/sprint_metrics.py data/sprint1_export.csv data/sprint1.json reports/sprint1_report.md
"""
import csv
import json
import sys
from pathlib import Path


def metrics(export_path, sprint_path):
    sprint = json.loads(Path(sprint_path).read_text(encoding="utf-8"))
    with open(export_path, encoding="utf-8", newline="") as fh:
        items = list(csv.DictReader(fh))
    for it in items:
        it["points"] = int(it["Story point estimate"] or 0)
        it["stretch"] = "stretch" in it["Labels"].split()
        it["done"] = it["Status"] == "Done"
    committed = sum(i["points"] for i in items if not i["stretch"])
    done_committed = sum(i["points"] for i in items if i["done"] and not i["stretch"])
    velocity = sum(i["points"] for i in items if i["done"])
    days = sprint["days"]
    actual = [committed] + [committed - sum(i["points"] for i in items if i["done"] and not i["stretch"] and i["Resolved"] <= d) for d in days]
    ideal = [round(committed - committed * k / len(days), 1) for k in range(len(days) + 1)]
    return {"name": sprint["name"], "committed": committed, "done_committed": done_committed, "velocity": velocity,
            "completion": round(100 * done_committed / committed, 1), "carry_over": [(i["Issue key"], i["Summary"], i["points"]) for i in items if not i["done"]],
            "actual": actual, "ideal": ideal}


def report(m):
    x = ", ".join(f"D{k}" for k in range(len(m["actual"])))
    L = [f"# {m['name']}: sprint report (generated)", "",
         f"- Committed: {m['committed']} points; done of committed: {m['done_committed']} ({m['completion']}%)",
         f"- Velocity (all done, including stretch): {m['velocity']} points",
         "- Carried over: " + (", ".join(f"{k} {s} ({p})" for k, s, p in m["carry_over"]) or "none"), "",
         "```mermaid", "xychart", f'    title "{m["name"]} burndown (story points)"', f"    x-axis [{x}]",
         f'    y-axis "Points remaining" 0 --> {m["committed"]}', f"    line [{', '.join(str(v) for v in m['ideal'])}]",
         f"    line [{', '.join(str(v) for v in m['actual'])}]", "```", "", "First line: ideal. Second line: actual."]
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    m = metrics(sys.argv[1], sys.argv[2])
    text = report(m)
    Path(sys.argv[3]).parent.mkdir(parents=True, exist_ok=True)
    Path(sys.argv[3]).write_text(text, encoding="utf-8")
    print(text.split("```")[0].strip())
    print("burndown actual:", m["actual"])
