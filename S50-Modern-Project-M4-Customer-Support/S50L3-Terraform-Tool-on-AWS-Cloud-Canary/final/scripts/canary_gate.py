"""Canary gate: compare the new revision (canary) with the current one (baseline) and decide.

python scripts/canary_gate.py canary.json   -> prints the decision; exit 0 PROMOTE, 1 ROLLBACK, 2 WAIT
canary.json: {"baseline": {"requests": n, "errors": n, "p95_ms": x, "handoff_rate": r}, "canary": {...}}
Error rate and latency are checked like the CloudWatch alarms do; hand-off rate is the business metric they miss.
"""
from __future__ import annotations

import json
import sys

RULES = {"min_requests": 200, "max_error_rate": 0.005, "error_ratio": 1.5, "latency_ratio": 1.2, "handoff_ratio": 1.3}


def decide(m: dict, rules: dict = RULES) -> tuple[str, list[str]]:
    b, c = m["baseline"], m["canary"]
    if c["requests"] < rules["min_requests"]:
        return "WAIT", [f"only {c['requests']} canary requests (need {rules['min_requests']})"]
    reasons = []
    b_err, c_err = b["errors"] / max(b["requests"], 1), c["errors"] / c["requests"]
    if c_err > max(rules["max_error_rate"], b_err * rules["error_ratio"]):
        reasons.append(f"error rate {c_err:.2%} vs baseline {b_err:.2%}")
    if c["p95_ms"] > b["p95_ms"] * rules["latency_ratio"]:
        reasons.append(f"p95 {c['p95_ms']} ms vs baseline {b['p95_ms']} ms")
    if c["handoff_rate"] > b["handoff_rate"] * rules["handoff_ratio"]:
        reasons.append(f"hand-off rate {c['handoff_rate']:.1%} vs baseline {b['handoff_rate']:.1%} (answers got worse)")
    return ("ROLLBACK", reasons) if reasons else ("PROMOTE", ["canary within limits"])


if __name__ == "__main__":
    decision, why = decide(json.load(open(sys.argv[1], encoding="utf-8")))
    print(decision + ": " + "; ".join(why))
    sys.exit({"PROMOTE": 0, "ROLLBACK": 1, "WAIT": 2}[decision])
