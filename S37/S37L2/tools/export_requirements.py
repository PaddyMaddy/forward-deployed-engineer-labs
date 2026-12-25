"""export_requirements.py: write the requirements of a BRD to CSV (for Jira import or a traceability matrix).
Usage:  python tools/export_requirements.py final/BRD_ClaimPilot_v1.0.md final/requirements.csv"""
import csv
import re
import sys
from pathlib import Path


def export(md, out):
    text = Path(md).read_text(encoding="utf-8")
    acs = {}
    for line in text.splitlines():
        m = re.match(r"^\| (AC-\d+) \| ([^|]+)\|", line)
        if m:
            for fr in re.findall(r"FR-\d+", m.group(2)):
                acs.setdefault(fr, []).append(m.group(1))
    rows = []
    for line in text.splitlines():
        m = re.match(r"^\| ((FR|DR|IR)-\d+) \| (.+?) \| (\w+'?\w*) \| (.+?) \|$", line)
        if m:
            rows.append({"id": m.group(1), "type": m.group(2), "requirement": m.group(3), "priority": m.group(4), "source": m.group(5),
                         "acceptance": ";".join(acs.get(m.group(1), []))})
    with open(out, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["id", "type", "requirement", "priority", "source", "acceptance"], lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    return rows


if __name__ == "__main__":
    rows = export(sys.argv[1], sys.argv[2])
    print(f"wrote {len(rows)} requirements to {sys.argv[2]}")
