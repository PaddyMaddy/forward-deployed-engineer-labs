"""estimate.py: three-point (PERT) estimate, critical path and fees for the engagement.

Expected duration E = (O + 4M + P) / 6, standard deviation (P - O) / 6. Tasks of kind "loe" (level of effort, such as
engagement management) cost effort but do not drive the schedule. The critical path is the longest chain of expected
durations through depends_on. P80 = E + 0.84 x SD of the critical path (normal approximation).
Usage:  python model/estimate.py model/estimate.csv model/day_rates.csv
"""
import csv
import math
import sys
from decimal import ROUND_HALF_UP, Decimal


def load(path):
    with open(path, encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def usd(x):
    """US dollars with thousands separators: 197000 -> $197,000."""
    return f"${int(Decimal(x).quantize(Decimal('1'), rounding=ROUND_HALF_UP)):,}"


def estimate(tasks_path, rates_path):
    rates = {r["role"]: Decimal(r["usd_per_day"]) for r in load(rates_path)}
    tasks = {}
    for r in load(tasks_path):
        o, m, p = (Decimal(r[k]) for k in ("optimistic_days", "most_likely_days", "pessimistic_days"))
        e = (o + 4 * m + p) / 6
        tasks[r["id"]] = dict(r, e=e, sd=(p - o) / 6, deps=[d for d in r["depends_on"].split(";") if d],
                              effort=e * Decimal(r["people"]), cost=e * Decimal(r["people"]) * rates[r["role"]])
    finish, via = {}, {}

    def ef(tid):                                   # earliest finish, memoized
        if tid not in finish:
            t = tasks[tid]
            start = max((ef(d) for d in t["deps"]), default=Decimal(0))
            via[tid] = max(t["deps"], key=ef) if t["deps"] else None
            finish[tid] = start + t["e"]
        return finish[tid]
    sched = [k for k, t in tasks.items() if t["kind"] == "task"]
    last = max(sched, key=ef)
    path, cur = [], last
    while cur:
        path.insert(0, cur)
        cur = via[cur]
    dur = ef(last)
    sd = Decimal(math.sqrt(sum(float(tasks[t]["sd"]) ** 2 for t in path)))
    q = lambda x: x.quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)   # noqa: E731
    return {"tasks": tasks, "critical_path": path, "duration_days": q(dur), "p80_days": q(dur + Decimal("0.84") * sd),
            "effort_days": q(sum(t["effort"] for t in tasks.values())),
            "fees_usd": sum(t["cost"] for t in tasks.values()).quantize(Decimal("1"), rounding=ROUND_HALF_UP)}


if __name__ == "__main__":
    r = estimate(sys.argv[1], sys.argv[2])
    for tid, t in r["tasks"].items():
        mark = "*" if tid in r["critical_path"] else " "
        print(f"{mark} {tid} {t['task'][:46]:<46} E {t['e']:.1f} d  effort {t['effort']:.1f} pd  {usd(t['cost'])}")
    print(f"Critical path: {' > '.join(r['critical_path'])}")
    print(f"Duration {r['duration_days']} working days expected, {r['p80_days']} at 80% confidence")
    print(f"Effort {r['effort_days']} person-days; PaddyMaddy fees {usd(r['fees_usd'])}")
