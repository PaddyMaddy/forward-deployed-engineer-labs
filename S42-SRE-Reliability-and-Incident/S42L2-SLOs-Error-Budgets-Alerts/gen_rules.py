"""Generate Prometheus recording and alerting rules from slo.yaml, so thresholds never drift from the SLO.

    python gen_rules.py > ../prometheus/slo-rules.yml
"""
from pathlib import Path

import yaml

from slo_calc import load

WINDOWS = ["5m", "30m", "1h", "6h", "3d"]


def rules(cfg: dict) -> dict:
    slo = cfg["slos"][0]
    budget = round(1 - slo["objective"], 6)
    route = slo["sli"]["route"]
    rec = [{"record": f"slo:answer_errors:ratio_rate{w}",
            "expr": f'sum(rate(http_requests_total{{route="{route}",code=~"5.."}}[{w}]))'
                    f' / sum(rate(http_requests_total{{route="{route}"}}[{w}]))'} for w in WINDOWS]
    alerts = []
    for r in cfg["alerting"]:
        thr = round(r["burn_rate"] * budget, 6)
        name = {"1h": "AnswerErrorBudgetFastBurn", "6h": "AnswerErrorBudgetBurn", "3d": "AnswerErrorBudgetSlowBurn"}[r["long"]]
        alerts.append({"alert": name,
                       "expr": f"slo:answer_errors:ratio_rate{r['long']} > {thr} and slo:answer_errors:ratio_rate{r['short']} > {thr}",
                       "for": "2m" if r["severity"] == "page" else "15m",
                       "labels": {"severity": r["severity"], "slo": slo["name"]},
                       "annotations": {"summary": f"{slo['name']}: burning error budget {r['burn_rate']}x too fast over {r['long']}",
                                       "runbook_url": "https://runbooks.example.com/ask-paddymaddy#error-budget"}})
    return {"groups": [{"name": "answer-slo-recording", "interval": "30s", "rules": rec},
                       {"name": "answer-slo-alerts", "rules": alerts}]}


if __name__ == "__main__":
    print(yaml.safe_dump(rules(load()), sort_keys=False, width=120), end="")
