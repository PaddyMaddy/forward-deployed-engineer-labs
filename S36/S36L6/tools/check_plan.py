"""check_plan.py: is a pilot plan complete? Sections present; at least 3 metrics, each with a numeric baseline, a numeric
target and a measurement source; entry and exit criteria and stop rules are not empty.
Usage:  python tools/check_plan.py pilot_plan.md
"""
import re
import sys
from pathlib import Path

SECTIONS = ["Scope", "Why now", "Success metrics", "Entry criteria", "Exit criteria", "Stop rules", "Timeline"]


def check(path):
    text = Path(path).read_text(encoding="utf-8")
    gaps = [f"missing section: {s}" for s in SECTIONS if f"## {s}" not in text]
    body = {s: (re.search(rf"^## {re.escape(s)}\n(.*?)(?=^## |\Z)", text, re.S | re.M) or [None, ""])[1].strip() for s in SECTIONS}
    rows = [r for r in re.findall(r"^\|(.+)\|$", body["Success metrics"], re.M) if not set(r) <= set("-| ")][1:]
    if len(rows) < 3:
        gaps.append(f"only {len(rows)} success metric(s) (need at least 3)")
    for r in rows:
        cells = [c.strip() for c in r.split("|")]
        if len(cells) < 4 or not re.search(r"\d", cells[1]) or not re.search(r"\d", cells[2]) or not cells[3]:
            gaps.append(f"metric '{cells[0]}' needs a numeric baseline, a numeric target and a source")
    gaps += [f"section '{s}' is empty" for s in ("Entry criteria", "Exit criteria", "Stop rules") if not body[s]]
    return gaps


if __name__ == "__main__":
    gaps = check(sys.argv[1])
    print("PLAN OK" if not gaps else f"{len(gaps)} gap(s):")
    for g in gaps:
        print("  -", g)
    sys.exit(1 if gaps else 0)
