"""capacity.py: sprint capacity in points from availability and past velocity, then a plan in priority order.

points per ideal day = sum of past velocities / sum of past (developer days x focus factor)
capacity = this sprint's developer days x focus factor x points per ideal day (rounded down)
Items are taken in rank order; an item that does not fit is skipped and reported (split it or leave it), smaller
items after it may still fit.
Usage:  python tools/capacity.py kit/team_availability.csv kit/history.json kit/sprint3_candidates.csv final/sprint3_plan.csv
"""
import csv
import json
import math
import sys
from decimal import Decimal


def plan(team_path, history_path, cand_path):
    h = json.loads(open(history_path, encoding="utf-8").read())
    focus = Decimal(str(h["focus_factor"]))
    rate = Decimal(sum(s["velocity"] for s in h["sprints"])) / (Decimal(sum(s["developer_days"] for s in h["sprints"])) * focus)
    days = sum(int(r["days_available"]) for r in csv.DictReader(open(team_path, encoding="utf-8", newline="")))
    cap = math.floor(Decimal(days) * focus * rate)
    chosen, skipped, used = [], [], 0
    for r in sorted(csv.DictReader(open(cand_path, encoding="utf-8", newline="")), key=lambda r: int(r["rank"])):
        p = int(r["points"])
        if used + p <= cap:
            chosen.append(r)
            used += p
        else:
            skipped.append(r)
    return {"developer_days": days, "points_per_ideal_day": rate.quantize(Decimal("0.01")), "capacity": cap, "committed": used, "chosen": chosen, "skipped": skipped}


if __name__ == "__main__":
    p = plan(*sys.argv[1:4])
    print(f"{p['developer_days']} developer days x 0.7 x {p['points_per_ideal_day']} points per ideal day = capacity {p['capacity']} points")
    for r in p["chosen"]:
        print(f"  commit {r['key']:<6} {r['points']:>2}  {r['summary']}")
    for r in p["skipped"]:
        print(f"  skip   {r['key']:<6} {r['points']:>2}  {r['summary']} (does not fit: split or next sprint)")
    print(f"committed {p['committed']} of {p['capacity']}")
    with open(sys.argv[4], "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["key", "summary", "points"])
        w.writerows([r["key"], r["summary"], r["points"]] for r in p["chosen"])
