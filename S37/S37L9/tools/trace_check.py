"""trace_check.py: every FR of the BRD is traced to an existing TDD section and to at least one test or acceptance criterion.
Usage:  python tools/trace_check.py input/BRD_ClaimPilot_v1.0.md final/TDD_ClaimPilot_v1.0.md final/trace_matrix.csv"""
import csv
import json
import re
import sys
from pathlib import Path


def check(brd, tdd, matrix, cases=None):
    frs = re.findall(r"^\| (FR-\d+) \|", Path(brd).read_text(encoding="utf-8"), re.M)
    acs = set(re.findall(r"^\| (AC-\d+) \|", Path(brd).read_text(encoding="utf-8"), re.M))
    sections = set(re.findall(r"^## (\d+\. .+)$", Path(tdd).read_text(encoding="utf-8"), re.M))
    names = {f"test_routing[{c['name']}]" for c in json.loads(Path(cases).read_text(encoding="utf-8"))} if cases else set()
    rows = {r["fr"]: r for r in csv.DictReader(open(matrix, encoding="utf-8", newline=""))}
    problems = [f"{fr}: not in the trace matrix" for fr in frs if fr not in rows]
    for fr, r in rows.items():
        if r["tdd_section"] not in sections:
            problems.append(f"{fr}: TDD section '{r['tdd_section']}' does not exist")
        tests = [t for t in r["tests"].split(";") if t]
        if not tests:
            problems.append(f"{fr}: no test")
        problems += [f"{fr}: unknown test '{t}'" for t in tests if t not in acs and t not in names]
    return problems, len(frs)


if __name__ == "__main__":
    problems, n = check(*sys.argv[1:5])
    print(f"{n} FRs traced: " + ("OK" if not problems else f"{len(problems)} problem(s)"))
    for p in problems:
        print("  -", p)
    sys.exit(1 if problems else 0)
