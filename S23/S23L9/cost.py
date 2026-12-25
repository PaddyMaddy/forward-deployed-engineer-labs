"""Estimate fine-tuning and serving cost, and compare self-hosting with a hosted API.

Usage: python cost.py [--config config/costs.yaml]
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import yaml

HOURS_PER_MONTH = 730  # 24 x 365 / 12
DAYS_PER_MONTH = HOURS_PER_MONTH / 24  # about 30.4: the same month on both sides


def estimate(c: dict) -> dict:
    price = c["gpu_hourly"]
    t, s, api, tr = c["training"], c["self_hosted"], c["api_reference"], c["traffic"]
    training = price[t["gpu"]] * t["hours_per_run"] * t["runs"]
    monthly_out = tr["requests_per_day"] * DAYS_PER_MONTH * tr["output_tokens"]
    monthly_in = tr["requests_per_day"] * DAYS_PER_MONTH * tr["input_tokens"]
    capacity_per_gpu = s["output_tokens_per_s"] * 3600 * HOURS_PER_MONTH * s["busy_share"]
    gpus = max(s["gpus"], math.ceil(monthly_out / capacity_per_gpu))
    self_hosted = gpus * price[s["gpu"]] * HOURS_PER_MONTH
    api_cost = monthly_in / 1e6 * api["input_per_million"] + monthly_out / 1e6 * api["output_per_million"]
    per_request_api = api_cost / (tr["requests_per_day"] * DAYS_PER_MONTH)
    return {
        "training_cost": round(training, 2),
        "monthly_output_tokens_M": round(monthly_out / 1e6, 1),
        "gpus_needed": gpus,
        "self_hosted_per_month": round(self_hosted, 2),
        "self_hosted_per_M_output_tokens": round(self_hosted / (monthly_out / 1e6), 3),
        "api_per_month": round(api_cost, 2),
        "break_even_requests_per_day": round(self_hosted / per_request_api / DAYS_PER_MONTH),
        "cheaper": "self-hosted" if self_hosted < api_cost else "hosted API",
    }


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="config/costs.yaml")
    a = ap.parse_args()
    print(json.dumps(estimate(yaml.safe_load(Path(a.config).read_text(encoding="utf-8"))), indent=1))
