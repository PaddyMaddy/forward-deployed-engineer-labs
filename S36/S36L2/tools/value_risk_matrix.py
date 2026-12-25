"""value_risk_matrix.py: place use cases on a value-vs-risk matrix and recommend an order.

Value = mean of volume_impact, time_saved, quality_impact, strategic_fit. Risk = mean of data_sensitivity, error_impact,
model_uncertainty, integration_complexity, change_impact. All 1-5.
Quadrants: value >= 3.5 and risk < 3.0 -> quick win (do now); value >= 3.5 and risk >= 3.0 -> strategic bet (do with
controls); value < 3.5 and risk < 3.0 -> fill-in (later); value < 3.5 and risk >= 3.0 -> avoid for now.
Writes analysis/value_risk_matrix.md with a Mermaid quadrant chart.
Usage:  python tools/value_risk_matrix.py analysis/use_cases.csv analysis/value_risk_matrix.md
"""
import csv
import sys
from decimal import ROUND_HALF_UP, Decimal

VALUE = ["volume_impact", "time_saved", "quality_impact", "strategic_fit"]
RISK = ["data_sensitivity", "error_impact", "model_uncertainty", "integration_complexity", "change_impact"]
ORDER = {"quick win": 1, "strategic bet": 2, "fill-in": 3, "avoid for now": 4}


def mean(r, cols):
    return (sum(Decimal(r[c]) for c in cols) / len(cols)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def classify(path):
    with open(path, encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh))
    out = []
    for r in rows:
        v, k = mean(r, VALUE), mean(r, RISK)
        q = ("quick win" if k < 3 else "strategic bet") if v >= Decimal("3.5") else ("fill-in" if k < 3 else "avoid for now")
        out.append({"id": r["id"], "use_case": r["use_case"], "value": v, "risk": k, "quadrant": q})
    return sorted(out, key=lambda x: (ORDER[x["quadrant"]], -x["value"], x["risk"]))


def to_unit(x):
    return ((x - 1) / 4).quantize(Decimal("0.01"))


def markdown(items):
    L = ["# Value vs risk: ClaimPilot candidate use cases (generated)", "", "```mermaid", "quadrantChart",
         "    title ClaimPilot use cases: value vs risk", "    x-axis Low risk --> High risk", "    y-axis Low value --> High value",
         "    quadrant-1 Strategic bet", "    quadrant-2 Quick win", "    quadrant-3 Fill-in", "    quadrant-4 Avoid for now"]
    L += [f"    {i['id']}: [{to_unit(i['risk'])}, {to_unit(i['value'])}]" for i in items]
    L += ["```", "", "| Order | Id | Use case | Value | Risk | Quadrant |", "|---|---|---|---|---|---|"]
    L += [f"| {n} | {i['id']} | {i['use_case']} | {i['value']} | {i['risk']} | {i['quadrant']} |" for n, i in enumerate(items, 1)]
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    items = classify(sys.argv[1])
    with open(sys.argv[2], "w", encoding="utf-8", newline="\n") as fh:
        fh.write(markdown(items))
    for n, i in enumerate(items, 1):
        print(f"{n:>2}. {i['id']} value {i['value']} risk {i['risk']}  {i['quadrant']:<14} {i['use_case']}")
