"""Compare two Trivy JSON reports (before / after an upgrade): counts per severity and the packages behind them.
Exit code 1 when the new report still has HIGH or CRITICAL findings (use it as a CI gate).

    python scan_compare.py reports/legacy.json reports/new.json
"""
from __future__ import annotations

import json
import sys
from collections import Counter


def summary(path: str) -> tuple[Counter, Counter]:
    sev, pkg = Counter(), Counter()
    for r in json.load(open(path, encoding="utf-8")).get("Results", []):
        for v in r.get("Vulnerabilities") or []:
            sev[v["Severity"]] += 1
            pkg[v["PkgName"]] += 1
    return sev, pkg


if __name__ == "__main__":
    (s1, p1), (s2, p2) = summary(sys.argv[1]), summary(sys.argv[2])
    for name, s, p in (("before", s1, p1), ("after", s2, p2)):
        print(f"{name:<7} CRITICAL {s['CRITICAL']:>3}  HIGH {s['HIGH']:>3}   top: {', '.join(f'{k} ({n})' for k, n in p.most_common(3)) or '-'}")
    sys.exit(1 if s2["CRITICAL"] or s2["HIGH"] else 0)
