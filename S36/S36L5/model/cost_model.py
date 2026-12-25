"""cost_model.py: the ClaimPilot business case in US dollars, from model/assumptions.csv.

Prints the summary, writes out/summary.md and out/cost_model.xlsx (Assumptions, Monthly and Summary sheets with live
formulas, so Finance can change an assumption and see the effect in Excel or LibreOffice).
Usage:  python model/cost_model.py model/assumptions.csv out
"""
import csv
import sys
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from estimate import estimate  # noqa: E402

D = Decimal
M = D(1_000_000)


def load(path):
    with open(path, encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh))
    a = {r["key"]: (r["value"] if r["key"] == "adoption_ramp" else D(r["value"])) for r in rows}
    here = Path(path).parent
    if (here / "estimate.csv").exists():                          # the fees come from the estimate, never retyped
        a["paddymaddy_fees_usd"] = estimate(here / "estimate.csv", here / "day_rates.csv")["fees_usd"]
        for r in rows:
            if r["key"] == "paddymaddy_fees_usd":
                r["value"] = str(a["paddymaddy_fees_usd"])
    return a, rows


def derived(a):
    rate = a["hourly_cost_usd"]
    d = {"baseline_per_claim": a["aht_baseline_min"] * rate / 60 + a["error_rate_baseline"] * a["rework_min"] * rate / 60,
         "new_aht_min": a["stp_rate"] * a["stp_check_min"] + (1 - a["stp_rate"]) * a["review_min"]}
    d["new_people_per_claim"] = d["new_aht_min"] * rate / 60 + a["error_rate_target"] * a["rework_min"] * rate / 60
    d["token_usd_per_claim"] = (a["input_tokens_per_claim"] * a["primary_input_usd_per_mtok"] + a["output_tokens_per_claim"] * a["primary_output_usd_per_mtok"]
                                + a["escalation_rate"] * (a["input_tokens_per_claim"] * a["escalation_input_usd_per_mtok"]
                                                          + a["output_tokens_per_claim"] * a["escalation_output_usd_per_mtok"])) / M
    d["one_time_total"] = (a["paddymaddy_fees_usd"] + a["client_one_time_usd"]) * (1 + a["contingency_rate"])
    d["one_time_per_month"] = d["one_time_total"] / a["one_time_months"]
    return d


def ramp(a, m):
    r = [D(x) for x in a["adoption_ramp"].split(";")]
    return r[m - 1] if m <= len(r) else r[-1]


def monthly(a, d):
    rows, cum = [], D(0)
    for m in range(1, int(a["horizon_months"]) + 1):
        ad, c = ramp(a, m), a["claims_per_month"]
        base = c * d["baseline_per_claim"]
        new = c * (ad * d["new_people_per_claim"] + (1 - ad) * d["baseline_per_claim"])
        tok = c * ad * d["token_usd_per_claim"]
        infra = a["infra_usd_month"] if m >= a["go_live_month"] else D(0)
        sup = a["support_usd_month"] if m >= a["support_start_month"] else D(0)
        one = d["one_time_per_month"] if m <= a["one_time_months"] else D(0)
        net = base - new - tok - infra - sup - one
        cum += net
        disc = 1 / (1 + a["discount_rate_annual"]) ** (D(m) / 12)
        rows.append(dict(month=m, adoption=ad, benefit=base - new, tokens=tok, infra=infra, support=sup, one_time=one, net=net, cumulative=cum, pv=net * disc))
    return rows


def summary(a, d, rows):
    s = {k: sum(r[k] for r in rows) for k in ("benefit", "tokens", "infra", "support", "one_time", "net", "pv")}
    s["run"] = s["tokens"] + s["infra"] + s["support"]
    s["roi"] = s["net"] / (s["run"] + s["one_time"])
    s["payback_month"] = next((r["month"] for r in rows if r["cumulative"] >= 0), None)
    steady = rows[-1]
    c = a["claims_per_month"]
    s["cost_per_claim_before"] = d["baseline_per_claim"]
    s["cost_per_claim_after"] = (c * (steady["adoption"] * d["new_people_per_claim"] + (1 - steady["adoption"]) * d["baseline_per_claim"])
                                 + steady["tokens"] + steady["infra"] + steady["support"]) / c
    s["steady_net_month"] = steady["net"]
    return s


def r2(x):
    return D(x).quantize(D("0.01"), rounding=ROUND_HALF_UP)


def usd(x):
    x = D(x).quantize(D("1"), rounding=ROUND_HALF_UP)
    return ("-" if x < 0 else "") + f"${abs(int(x)):,}"


def sensitivity(a, stp):
    b = dict(a, stp_rate=D(stp))
    db = derived(b)
    return summary(b, db, monthly(b, db))


def report(a, d, s):
    lower = a["stp_rate"] - D("0.10")
    low = sensitivity(a, lower)
    return [("Model cost per item", f"${d['token_usd_per_claim']:.4f}"),
            ("Intake effort per item", f"{a['aht_baseline_min']} -> {r2(d['new_aht_min'])} min"),
            ("Cost per item (people + run)", f"${r2(s['cost_per_claim_before'])} -> ${r2(s['cost_per_claim_after'])}"),
            ("One-time cost (incl. contingency)", usd(s["one_time"])),
            (f"Run cost over {a['horizon_months']} months", f"{usd(s['run'])} (model tokens {usd(s['tokens'])})"),
            (f"Benefit over {a['horizon_months']} months", usd(s["benefit"])),
            ("Net benefit", usd(s["net"])),
            (f"NPV at {r2(a['discount_rate_annual'] * 100)}%", usd(s["pv"])),
            ("ROI over the horizon", f"{r2(s['roi'] * 100)}%"),
            ("Payback", f"month {s['payback_month']}"),
            ("Steady-state net benefit per month", usd(s["steady_net_month"])),
            (f"Sensitivity: straight-through {lower * 100:.0f}% instead of {a['stp_rate'] * 100:.0f}%", f"net benefit {usd(low['net'])}, payback month {low['payback_month']}")]


def write_xlsx(a, rows_raw, d, path):
    from openpyxl import Workbook
    from openpyxl.styles import Font
    wb = Workbook()
    ws = wb.active
    ws.title = "Assumptions"
    ws.append(["key", "value", "unit", "source"])
    pos = {}
    for r in rows_raw:
        v = r["value"] if r["key"] == "adoption_ramp" else float(D(r["value"]))
        ws.append([r["key"], v, r["unit"], r["source"]])
        pos[r["key"]] = f"Assumptions!B{ws.max_row}"
    A = pos
    ws.append([])
    ws.append(["derived", "formula", "", ""])

    def add(k, fml):
        ws.append([k, fml])
        pos[k] = f"Assumptions!B{ws.max_row}"
    add("baseline_per_claim", f"={A['aht_baseline_min']}/60*{A['hourly_cost_usd']}+{A['error_rate_baseline']}*{A['rework_min']}/60*{A['hourly_cost_usd']}")
    add("new_aht_min", f"={A['stp_rate']}*{A['stp_check_min']}+(1-{A['stp_rate']})*{A['review_min']}")
    add("new_people_per_claim", f"={pos['new_aht_min']}/60*{A['hourly_cost_usd']}+{A['error_rate_target']}*{A['rework_min']}/60*{A['hourly_cost_usd']}")
    add("token_usd_per_claim", f"=({A['input_tokens_per_claim']}*{A['primary_input_usd_per_mtok']}+{A['output_tokens_per_claim']}*{A['primary_output_usd_per_mtok']}"
                               f"+{A['escalation_rate']}*({A['input_tokens_per_claim']}*{A['escalation_input_usd_per_mtok']}+{A['output_tokens_per_claim']}*{A['escalation_output_usd_per_mtok']}))/1000000")
    add("one_time_total", f"=({A['paddymaddy_fees_usd']}+{A['client_one_time_usd']})*(1+{A['contingency_rate']})")
    add("one_time_per_month", f"={pos['one_time_total']}/{A['one_time_months']}")
    m = wb.create_sheet("Monthly")
    m.append(["month", "adoption", "benefit_usd", "tokens_usd", "infra_usd", "support_usd", "one_time_usd", "net_usd", "cumulative_usd", "discount_factor", "pv_usd"])
    for i, r in enumerate(monthly(a, d), start=2):
        mo = r["month"]
        m.append([mo, float(r["adoption"]),
                  f"={A['claims_per_month']}*B{i}*({pos['baseline_per_claim']}-{pos['new_people_per_claim']})",
                  f"={A['claims_per_month']}*B{i}*{pos['token_usd_per_claim']}",
                  f"={A['infra_usd_month']}*{1 if mo >= a['go_live_month'] else 0}",
                  f"={A['support_usd_month']}*{1 if mo >= a['support_start_month'] else 0}",
                  f"={pos['one_time_per_month']}*{1 if mo <= a['one_time_months'] else 0}",
                  f"=C{i}-D{i}-E{i}-F{i}-G{i}",
                  f"=H{i}" if i == 2 else f"=I{i - 1}+H{i}",
                  f"=1/(1+{A['discount_rate_annual']})^(A{i}/12)",
                  f"=H{i}*J{i}"])
    last = m.max_row
    s = wb.create_sheet("Summary")
    s.append(["measure", "USD"])
    for label, col in (("Benefit", "C"), ("Model tokens", "D"), ("Infrastructure", "E"), ("Support", "F"), ("One-time", "G"), ("Net benefit", "H"), ("NPV", "K")):
        s.append([label, f"=SUM(Monthly!{col}2:{col}{last})"])
    s.append(["ROI", "=B7/(B3+B4+B5+B6)"])
    for cell in ("A1", "B1"):
        s[cell].font = Font(bold=True)
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    wb.save(path)


if __name__ == "__main__":
    a, raw = load(sys.argv[1])
    out = Path(sys.argv[2] if len(sys.argv) > 2 else "out")
    d = derived(a)
    rows = monthly(a, d)
    s = summary(a, d, rows)
    lines = report(a, d, s)
    width = max(len(k) for k, _ in lines)
    print("\n".join(f"{k:<{width}}  {v}" for k, v in lines))
    out.mkdir(exist_ok=True)
    (out / "summary.md").write_text("# Business case (generated by model/cost_model.py)\n\n| Measure | Value |\n|---|---|\n"
                                    + "\n".join(f"| {k} | {v} |" for k, v in lines) + "\n", encoding="utf-8")
    write_xlsx(a, raw, d, out / "cost_model.xlsx")
    print(f"wrote {out / 'summary.md'} and {out / 'cost_model.xlsx'}")
