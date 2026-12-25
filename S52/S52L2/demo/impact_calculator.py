"""Client impact calculator for the demo: savings, cost and payback from pilot measurements and stated assumptions.

python demo/impact_calculator.py [assumptions.json]
Every input is in demo/assumptions.json with its source, so the client can change any number in the meeting.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def calculate(a: dict) -> dict:
    v = {k: x["value"] for k, x in a.items()}
    hours_saved = v["claims_per_month"] * (v["minutes_per_claim_before"] - v["minutes_per_claim_after"]) / 60
    staff_saving = hours_saved * v["loaded_cost_usd_per_hour"]
    call_saving = v["status_calls_avoided_per_month"] * v["cost_per_call_usd"]
    ai_cost = v["claims_per_month"] * v["ai_cost_usd_per_claim"] + v["platform_cost_usd_per_month"]
    net = staff_saving + call_saving - ai_cost
    payback = v["one_time_cost_usd"] / net if net > 0 else float("inf")
    return {"hours_saved_per_month": round(hours_saved), "staff_saving_usd": round(staff_saving), "call_saving_usd": round(call_saving),
            "run_cost_usd": round(ai_cost), "net_benefit_usd_per_month": round(net), "payback_months": round(payback, 1)}


def sensitivity(a: dict, key: str, factors=(0.5, 0.75, 1.0, 1.25)) -> list[tuple[float, float]]:
    out = []
    for fct in factors:
        b = json.loads(json.dumps(a))
        b[key]["value"] *= fct
        out.append((fct, calculate(b)["payback_months"]))
    return out


def usd(x: float) -> str:
    return f"${x:,.0f}"


if __name__ == "__main__":
    a = json.loads(Path(sys.argv[1] if len(sys.argv) > 1 else HERE / "assumptions.json").read_text(encoding="utf-8"))
    r = calculate(a)
    for k, val in r.items():
        print(f"{k:<28} {usd(val) if k.endswith('_usd') or k.endswith('_month') and 'usd' in k else val}")
    print("payback if fewer status calls are avoided than planned:")
    for fct, pb in sensitivity(a, "status_calls_avoided_per_month"):
        print(f"  {fct:>4.0%} of plan -> {pb} months")
