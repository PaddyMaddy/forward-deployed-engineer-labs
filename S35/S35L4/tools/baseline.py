"""baseline.py: measure the AS-IS process from samples: effort, errors, turnaround and cost.

Inputs (CSV): a time-and-motion sample (one row per claim, step columns end in _min), an optional QA sample
(critical_errors, rework_min) and an optional turnaround sample (the column named by tat_column in params.json, plus
docs_complete_first_time), and params.json (volume, hourly cost, turnaround column, unit and SLA, FX). Prints the baseline and writes baseline_report.md.
Usage:  python tools/baseline.py data/params.json data/time_motion.csv [data/qa_sample.csv] [data/tat_sample.csv]
"""
import csv
import json
import math
import statistics
import sys
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path


def usd(x):
    """US dollars with thousands separators: 168750 -> $168,750."""
    x = Decimal(x).quantize(Decimal("1"), rounding=ROUND_HALF_UP)
    return ("-" if x < 0 else "") + f"${abs(int(x)):,}"


def pct(values, p):
    """Nearest-rank percentile (what a spreadsheet PERCENTILE.INC would roughly give; simple to explain)."""
    v = sorted(values)
    return v[max(0, math.ceil(p / 100 * len(v)) - 1)]


def read(path):
    with open(path, encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def baseline(params_path, tm_path, qa_path=None, tat_path=None):
    P = json.loads(Path(params_path).read_text(encoding="utf-8"))
    tm = read(tm_path)
    steps = [c for c in tm[0] if c.endswith("_min")]
    totals = [sum(Decimal(r[c]) for c in steps) for r in tm]
    aht = sum(totals) / len(totals)
    out = {"sample": len(tm), "aht_min": aht.quantize(Decimal("0.01")),
           "aht_median_min": Decimal(statistics.median(totals)).quantize(Decimal("0.01")),
           "aht_p90_min": pct(totals, 90),
           "steps": {c[:-4]: (sum(Decimal(r[c]) for r in tm) / len(tm)).quantize(Decimal("0.01")) for c in steps},
           "incomplete_pct_tm": (Decimal(sum(r.get("docs_complete") == "N" for r in tm)) * 100 / len(tm)).quantize(Decimal("0.1"))}
    vol, rate = Decimal(P["claims_per_month"]), Decimal(P["hourly_cost_usd"])
    intake_hours = vol * aht / 60
    out["intake_hours_month"] = intake_hours.quantize(Decimal("0.1"))
    out["intake_cost_month"] = (intake_hours * rate).quantize(Decimal("0.01"))
    rework_cost = Decimal(0)
    if qa_path:
        qa = read(qa_path)
        errs = [r for r in qa if int(r["critical_errors"]) > 0]
        err_rate = Decimal(len(errs)) / len(qa)
        rework = sum(Decimal(r["rework_min"]) for r in errs) / len(errs)
        out.update(qa_sample=len(qa), error_rate_pct=(err_rate * 100).quantize(Decimal("0.1")), rework_min=rework.quantize(Decimal("0.1")))
        fields = {}
        for r in errs:
            for fld in r["error_fields"].split(";"):
                fields[fld] = fields.get(fld, 0) + 1
        out["error_fields"] = dict(sorted(fields.items(), key=lambda kv: -kv[1]))
        rework_hours = vol * err_rate * rework / 60
        out["rework_hours_month"] = rework_hours.quantize(Decimal("0.1"))
        rework_cost = rework_hours * rate
        out["rework_cost_month"] = rework_cost.quantize(Decimal("0.01"))
    if tat_path:
        tat = read(tat_path)
        days = [Decimal(r[P["tat_column"]]) for r in tat]
        out.update(tat_sample=len(tat), tat_median=Decimal(statistics.median(days)).quantize(Decimal("0.1")), tat_p90=pct(days, 90),
                   within_sla_pct=(Decimal(sum(d <= Decimal(P["sla"]) for d in days)) * 100 / len(days)).quantize(Decimal("0.1")),
                   incomplete_first_time_pct=(Decimal(sum(r["docs_complete_first_time"] == "N" for r in tat)) * 100 / len(tat)).quantize(Decimal("0.1")))
    total = out["intake_cost_month"] + rework_cost
    out["total_cost_month"] = total.quantize(Decimal("0.01"))
    out["cost_per_claim"] = (total / vol).quantize(Decimal("0.01"))
    return P, out


def report(P, b):
    L = [f"# AS-IS baseline: {P['process']} ({P['client']})", "",
         f"Samples: time-and-motion {b['sample']} {P.get('unit', 'claims')}" + (f", QA {b['qa_sample']} {P.get('unit', 'claims')}" if "qa_sample" in b else "") + (f", turnaround {b['tat_sample']} {P.get('unit', 'claims')}" if "tat_sample" in b else ""), "",
         "| Measure | Value |", "|---|---|",
         f"| Average handling time | {b['aht_min']} min (median {b['aht_median_min']}, p90 {b['aht_p90_min']}) |"]
    L += [f"| Step: {k.replace('_', ' ')} | {v} min |" for k, v in b["steps"].items()]
    if "error_rate_pct" in b:
        L += [f"| Claims with a critical keying error | {b['error_rate_pct']}% (rework {b['rework_min']} min each) |",
              "| Fields most often wrong | " + ", ".join(f"{k} ({v})" for k, v in b["error_fields"].items()) + " |"]
    if "tat_median" in b:
        L += [f"| Turnaround ({P['tat_unit']}) | median {b['tat_median']}, p90 {b['tat_p90']}; within target (at most {P['sla']} {P['tat_unit']}): {b['within_sla_pct']}% |",
              f"| Incomplete at first submission | {b['incomplete_first_time_pct']}% |"]
    L += [f"| Intake effort per month | {b['intake_hours_month']} hours = {usd(b['intake_cost_month'])} |"]
    if "rework_cost_month" in b:
        L += [f"| Rework per month | {b['rework_hours_month']} hours = {usd(b['rework_cost_month'])} |"]
    L += [f"| Total people cost per month | {usd(b['total_cost_month'])} |",
          f"| Cost per {P.get('unit', 'claims').rstrip('s')} | ${b['cost_per_claim']} |"]
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    P, b = baseline(*sys.argv[1:5])
    text = report(P, b)
    Path("baseline_report.md").write_text(text, encoding="utf-8")
    print(text.replace("| ", "").replace(" |", "").replace("|---|---|\n", ""))
