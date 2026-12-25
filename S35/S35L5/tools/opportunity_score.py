"""opportunity_score.py: score and rank automation opportunities.

Score = 0.40 x value + 0.25 x feasibility + 0.20 x data readiness + 0.15 x (6 - risk); all inputs 1-5.
Anything with risk 5 or feasibility 1 is marked "not now" whatever its score.
Usage:  python tools/opportunity_score.py final/opportunities.csv
"""
import csv
import sys
from decimal import Decimal

W = {"value": Decimal("0.40"), "feasibility": Decimal("0.25"), "data_readiness": Decimal("0.20"), "risk": Decimal("0.15")}


def score(path):
    with open(path, encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh))
    out = []
    for r in rows:
        v = {k: int(r[k]) for k in W}
        bad = [k for k, x in v.items() if not 1 <= x <= 5]
        if bad:
            raise ValueError(f"{r['id']}: {bad} must be 1-5")
        s = W["value"] * v["value"] + W["feasibility"] * v["feasibility"] + W["data_readiness"] * v["data_readiness"] + W["risk"] * (6 - v["risk"])
        verdict = "not now" if v["risk"] == 5 or v["feasibility"] == 1 else ("do first" if s >= Decimal("4.0") else "next" if s >= Decimal("3.2") else "later")
        out.append((r["id"], r["opportunity"], r["approach"], s.quantize(Decimal("0.01")), verdict))
    return sorted(out, key=lambda x: (x[4] == "not now", -x[3]))


if __name__ == "__main__":
    for i, (oid, name, approach, s, verdict) in enumerate(score(sys.argv[1]), 1):
        print(f"{i}. {oid} {s}  {verdict:<8} {name} [{approach}]")
