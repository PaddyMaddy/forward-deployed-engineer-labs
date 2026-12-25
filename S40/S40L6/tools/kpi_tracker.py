"""kpi_tracker.py: weekly KPIs against baseline and targets, pilot exit check (last 4 weeks), and realised savings vs plan.

Saving per claim through ClaimPilot = (baseline effort + baseline rework) - (actual effort + actual rework), in USD at the
hourly cost; savings = pilot claims x adoption x saving per claim; net = savings - pilot run cost.
Usage:  python tools/kpi_tracker.py kpi/weekly_kpis.csv kpi/params.json kpi/kpi_report.md
"""
import csv
import json
import sys
from decimal import ROUND_HALF_UP, Decimal as D
from pathlib import Path


def usd(x):
    """Whole US dollars with thousands separators: -4821.6 -> -$4,822."""
    n = int(D(x).quantize(D("1"), rounding=ROUND_HALF_UP))
    return ("-" if n < 0 else "") + f"${abs(n):,}"


def track(kpi_path, params_path):
    P = json.loads(Path(params_path).read_text(encoding="utf-8"))
    rows = list(csv.DictReader(open(kpi_path, encoding="utf-8", newline="")))
    rate, rework = D(P["hourly_cost_usd"]), D(P["rework_min"])
    base = D(P["baseline"]["aht_min"]) / 60 * rate + D(P["baseline"]["error_rate"]) * rework / 60 * rate
    weeks = []
    for r in rows:
        now = D(r["aht_min"]) / 60 * rate + D(r["error_rate"]) * rework / 60 * rate
        saved = D(r["pilot_claims"]) * D(r["adoption"]) * (base - now)
        weeks.append(dict(r, saving_per_claim=(base - now).quantize(D("0.01")), savings=saved.quantize(D("1")),
                          net=(saved - D(P["pilot_run_cost_usd_per_week"])).quantize(D("1"))))
    last4 = rows[-4:]
    avg = lambda k: sum(D(r[k]) for r in last4) / 4  # noqa: E731
    sat = [D(r["satisfaction"]) for r in rows if r["satisfaction"]]
    t = P["targets"]
    exit_checks = {"intake effort (last 4 weeks)": (avg("aht_min").quantize(D("0.01")), avg("aht_min") <= D(t["aht_min"])),
                   "error rate (last 4 weeks)": ((avg("error_rate") * 100).quantize(D("0.01")), avg("error_rate") <= D(t["error_rate"])),
                   "turnaround p90 (last 4 weeks)": (avg("tat_p90_days").quantize(D("0.01")), avg("tat_p90_days") <= D(t["tat_p90_days"])),
                   "reviewer satisfaction (latest)": (sat[-1], sat[-1] >= D(t["satisfaction"])),
                   "no Sev1 in the pilot": (sum(int(r["sev1"]) for r in rows), all(r["sev1"] == "0" for r in rows))}
    total = sum(w["savings"] for w in weeks)
    net = sum(w["net"] for w in weeks)
    plan = D(P["business_case_weekly_benefit_usd_at_pilot"]) * len(rows)
    return {"weeks": weeks, "exit": exit_checks, "savings": total, "net": net, "plan": plan, "vs_plan_pct": (100 * total / plan).quantize(D("0.1")),
            "go": all(ok for _, ok in exit_checks.values())}


def report(r):
    w = r["weeks"]
    L = ["# ClaimPilot pilot KPIs (generated)", "", "| Week | Claims | Adoption | Straight-through | Effort (min) | Errors | p90 (days) | Saving / claim | Net saving |", "|---|---|---|---|---|---|---|---|---|"]
    L += [f"| {x['week_start']} | {x['pilot_claims']} | {D(x['adoption']) * 100:.0f}% | {D(x['straight_through']) * 100:.0f}% | {x['aht_min']} | {D(x['error_rate']) * 100:.1f}% | {x['tat_p90_days']} | ${x['saving_per_claim']} | {usd(x['net'])} |" for x in w]
    L += ["", "## Pilot exit (last four weeks)"] + [f"- {'met' if ok else 'NOT met'}: {k} = {v}" for k, (v, ok) in r["exit"].items()]
    L += ["", f"Savings over {len(w)} weeks: {usd(r['savings'])} (plan {usd(r['plan'])}, {r['vs_plan_pct']}% of plan); net of pilot run cost: {usd(r['net'])}.", "",
          "```mermaid", "xychart", '    title "Intake effort per claim (minutes) by pilot week"', f"    x-axis [{', '.join(f'W{i}' for i in range(1, len(w) + 1))}]",
          '    y-axis "Minutes" 0 --> 15', f"    bar [{', '.join(x['aht_min'] for x in w)}]", "```"]
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    r = track(sys.argv[1], sys.argv[2])
    text = report(r)
    Path(sys.argv[3]).write_text(text, encoding="utf-8")
    print(text.split("```")[0].strip())
    print("PILOT EXIT: MET" if r["go"] else "PILOT EXIT: NOT MET")
