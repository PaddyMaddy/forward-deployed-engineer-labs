"""uat_report.py: UAT progress and the exit decision from the scenario, result and defect CSVs.

Usage:  python tools/uat_report.py uat 2 2027-03-12      (folder, cycle, as-of date)
Exit rules (entry_exit_criteria.md): all P1 passed; at least 95% passed; no open S1/S2; at most 5 open S3 deferred with a workaround.
"""
import csv
import sys
from pathlib import Path


def rows(p):
    with open(p, encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def open_on(d, as_of):
    return d["found_on"] <= as_of and (not d["closed_on"] or d["closed_on"] > as_of)


def report(folder, cycle, as_of):
    folder = Path(folder)
    scen = {s["id"]: s for s in rows(folder / "uat_scenarios.csv")}
    res = [r for r in rows(folder / f"results_cycle{cycle}.csv") if not r["executed_on"] or r["executed_on"] <= as_of]   # executed by the report date
    defects = rows(folder / "defects.csv")
    counts = {}
    for r in res:
        counts[r["status"]] = counts.get(r["status"], 0) + 1
    p1 = [r for r in res if scen[r["scenario"]]["priority"] == "P1"]
    p1_fail = [r["scenario"] for r in p1 if r["status"] != "Pass"]
    pass_rate = counts.get("Pass", 0) / len(res)
    open_d = [d for d in defects if open_on(d, as_of)]
    by_sev = {s: [d["id"] for d in open_d if d["severity"] == s] for s in ("S1", "S2", "S3", "S4")}
    s3_ok = all(d["status"] == "Deferred" and "workaround" in d["triage_decision"].lower() for d in open_d if d["severity"] == "S3")
    checks = {"all P1 passed": not p1_fail, "at least 95% passed": pass_rate >= 0.95, "no open S1/S2": not by_sev["S1"] and not by_sev["S2"],
              "open S3 at most 5 with workaround": len(by_sev["S3"]) <= 5 and s3_ok}
    return {"counts": counts, "pass_rate": round(100 * pass_rate, 1), "p1_fail": p1_fail, "open": by_sev, "checks": checks, "go": all(checks.values())}


if __name__ == "__main__":
    folder, cycle, as_of = sys.argv[1], sys.argv[2], sys.argv[3]
    r = report(folder, cycle, as_of)
    print(f"UAT cycle {cycle} as of {as_of}: " + ", ".join(f"{k} {v}" for k, v in sorted(r["counts"].items())) + f" (pass rate {r['pass_rate']}%)")
    print("P1 not passed: " + (", ".join(r["p1_fail"]) or "none"))
    print("Open defects: " + ", ".join(f"{s} {len(v)}" + (f" ({', '.join(v)})" if v else "") for s, v in r["open"].items()))
    for k, ok in r["checks"].items():
        print(f"  {'pass' if ok else 'FAIL'}  {k}")
    print("UAT EXIT: GO" if r["go"] else "UAT EXIT: NO-GO")
