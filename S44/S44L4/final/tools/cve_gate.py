"""Fail the build when NuGet packages have known vulnerabilities at or above a severity.

    dotnet list package --vulnerable --include-transitive --format json > out/vulnerable.json
    python tools/cve_gate.py out/vulnerable.json --fail-on high
Reads the JSON report of `dotnet list package --vulnerable` (format version 1).
"""
from __future__ import annotations

import argparse
import json
import sys

ORDER = ["low", "moderate", "high", "critical"]


def findings(report: dict) -> list[dict]:
    out = []
    for proj in report.get("projects", []):
        for fw in proj.get("frameworks", []):
            for kind in ("topLevelPackages", "transitivePackages"):
                for pkg in fw.get(kind, []):
                    for v in pkg.get("vulnerabilities", []):
                        out.append({"project": proj["path"].replace("\\", "/").split("/")[-1], "framework": fw["framework"], "package": pkg["id"],
                                    "version": pkg.get("resolvedVersion"), "severity": v["severity"].lower(), "advisory": v["advisoryurl"],
                                    "transitive": kind == "transitivePackages"})
    return out


def gate(report: dict, fail_on: str) -> tuple[bool, list[dict]]:
    f = findings(report)
    bad = [x for x in f if ORDER.index(x["severity"]) >= ORDER.index(fail_on)]
    return not bad, f


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("report")
    ap.add_argument("--fail-on", default="high", choices=ORDER)
    a = ap.parse_args()
    ok, f = gate(json.load(open(a.report, encoding="utf-8-sig")), a.fail_on)
    for x in f:
        print(f"{x['severity'].upper():<9}{x['package']} {x['version']} ({'transitive' if x['transitive'] else 'direct'}, {x['project']}, {x['framework']}) {x['advisory']}")
    print(f"{len(f)} vulnerable package(s); gate (fail on {a.fail_on} or worse): {'PASSED' if ok else 'FAILED'}")
    sys.exit(0 if ok else 1)
