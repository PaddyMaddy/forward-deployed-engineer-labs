"""readiness.py: go / no-go from the go-live checklist: every mandatory item Done (or N/A with a reason).
Usage:  python tools/readiness.py golive/go_live_checklist.csv 2027-03-17"""
import csv
import sys


def readiness(path, as_of):
    rows = list(csv.DictReader(open(path, encoding="utf-8", newline="")))
    mand = [r for r in rows if r["mandatory"] == "Y"]
    done = [r for r in mand if r["status"] in ("Done", "N/A")]
    blocking = [r for r in mand if r["status"] not in ("Done", "N/A")]
    late = [r for r in rows if r["status"] == "Open" and r["due"] < as_of]
    return {"mandatory": len(mand), "done": len(done), "pct": round(100 * len(done) / len(mand), 1), "blocking": blocking,
            "late": late, "optional_open": [r for r in rows if r["mandatory"] == "N" and r["status"] != "Done"], "go": not blocking}


if __name__ == "__main__":
    r = readiness(sys.argv[1], sys.argv[2])
    print(f"Mandatory items done: {r['done']}/{r['mandatory']} ({r['pct']}%)")
    for b in r["blocking"]:
        print(f"  BLOCKING {b['id']} {b['item']} - {b['owner']} (due {b['due']})")
    for o in r["optional_open"]:
        print(f"  open (not blocking) {o['id']} {o['item']} - {o['owner']}")
    print("GO" if r["go"] else "NO-GO until the blocking items are done")
