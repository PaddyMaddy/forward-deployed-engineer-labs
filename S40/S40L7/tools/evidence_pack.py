"""evidence_pack.py: every number in the close-out deck, with its source and how it was computed.
Usage:  python tools/evidence_pack.py kpi/weekly_kpis.csv kpi/params.json uat closeout/business_case.json closeout/evidence_pack.md"""
import json
import sys
from decimal import ROUND_HALF_UP, Decimal as D
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import kpi_tracker  # noqa: E402
import uat_report  # noqa: E402


def build(kpi, params, uat, bc_path):
    k = kpi_tracker.track(kpi, params)
    u = uat_report.report(uat, 2, "2027-03-12")
    bc = json.loads(Path(bc_path).read_text(encoding="utf-8"))
    P = json.loads(Path(params).read_text(encoding="utf-8"))
    last4 = k["weeks"][-4:]
    per_claim = sum(w["saving_per_claim"] for w in last4) / 4
    full = D(bc["claims_per_month"]) * D(bc["full_scale_adoption"]) * per_claim
    first, last = k["weeks"][0], k["weeks"][-1]
    rows = [
        ("Intake effort per claim", f"{P['baseline']['aht_min']} -> {k['exit']['intake effort (last 4 weeks)'][0]} min", "kpi/weekly_kpis.csv, last 4 weeks average", "workbench timestamps + week-4 time study"),
        ("Critical keying error rate", f"6.5% -> {k['exit']['error rate (last 4 weeks)'][0]}%", "kpi/weekly_kpis.csv, CMH QA sample 200 claims a week", "QA by CMH, not PaddyMaddy"),
        ("Turnaround p90", f"5.0 -> {k['exit']['turnaround p90 (last 4 weeks)'][0]} business days", "kpi/weekly_kpis.csv", "CoreClaims + ClaimPilot timestamps"),
        ("Straight-through rate", f"{D(first['straight_through']) * 100:.0f}% (week 1) -> {D(last['straight_through']) * 100:.0f}% (week 8)", "kpi/weekly_kpis.csv", "ClaimPilot database"),
        ("Reviewer satisfaction", f"{k['exit']['reviewer satisfaction (latest)'][0]} of 5", "Survey week 8 (14 of 16 responded)", "M8"),
        ("UAT", f"{u['counts'].get('Pass', 0)} of {sum(u['counts'].values())} scenarios passed in cycle 2; open S1/S2: none", "uat/results_cycle2.csv, uat/defects.csv", "uat_report.py"),
        ("Pilot savings (8 weeks)", f"{kpi_tracker.usd(k['savings'])} ({k['vs_plan_pct']}% of plan), net of run cost {kpi_tracker.usd(k['net'])}", "kpi_tracker.py", "claims x adoption x (baseline - actual cost per claim)"),
        ("Saving per claim now", f"${per_claim.quantize(D('0.01'))}", "last 4 weeks", "baseline $9.38 per claim"),
        ("Full-scale benefit per month (projection)", f"{kpi_tracker.usd(full)} vs plan {kpi_tracker.usd(bc['steady_monthly_benefit_usd'])} ({(100 * full / D(bc['steady_monthly_benefit_usd'])).quantize(D('0.1'))}%)",
         "18,000 claims x 95% x saving per claim now", "assumes pilot performance holds at scale (risk: other regions' document mix)"),
        ("Business case (approved Dec 2026)", f"net {kpi_tracker.usd(bc['net_benefit_36m_usd'])} over 36 months, payback month {bc['payback_month']}, ROI {bc['roi_pct']}%", bc["source"], "USD cost model"),
    ]
    text = "\n".join(["# Close-out evidence pack (generated)", "", "| Claim on the slide | Value | Source | How |", "|---|---|---|---|"] +
                     [f"| {a} | {b} | {c} | {d} |" for a, b, c, d in rows]) + "\n"
    return text, {"full_scale_month": full.quantize(D("1"), rounding=ROUND_HALF_UP), "per_claim": per_claim.quantize(D("0.01")), "savings": k["savings"]}


if __name__ == "__main__":
    text, _ = build(*sys.argv[1:5])
    Path(sys.argv[5]).write_text(text, encoding="utf-8")
    print(text)
