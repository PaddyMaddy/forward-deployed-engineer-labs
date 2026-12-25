"""Generate the two PaddyMaddy sample datasets used in this demo (fixed seed: same files every time).

data/ticket_effort.csv   - regression: hours to resolve a support ticket
data/customer_churn.csv  - classification: did a (sample) customer cancel within 90 days
"""
from pathlib import Path

import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
OUT = Path(__file__).parent / "data"


def ticket_effort(n: int = 600) -> pd.DataFrame:
    category = rng.choice(["network", "access", "hardware", "billing", "software"], n, p=[0.25, 0.25, 0.15, 0.15, 0.2])
    priority = rng.choice([1, 2, 3, 4], n, p=[0.1, 0.25, 0.4, 0.25])
    comments = rng.poisson(4, n)
    reopened = rng.random(n) < 0.12
    text_len = rng.integers(40, 900, n)
    base = {"network": 6, "access": 2, "hardware": 10, "billing": 4, "software": 5}
    hours = (np.array([base[c] for c in category]) + (5 - priority) * 1.5 + comments * 0.9 + reopened * 7
             + text_len / 300 + rng.normal(0, 2.0, n))
    return pd.DataFrame({"ticket_id": [f"TCK-{i:05d}" for i in range(1, n + 1)], "category": category, "priority": priority,
                         "comments": comments, "reopened": reopened.astype(int), "text_length": text_len,
                         "resolution_hours": hours.clip(0.5).round(1)})


def customer_churn(n: int = 800) -> pd.DataFrame:
    tenure = rng.integers(1, 72, n)
    spend = rng.normal(120, 45, n).clip(15).round(2)
    tickets = rng.poisson(2, n)
    nps = rng.integers(0, 11, n)
    plan = rng.choice(["basic", "pro", "enterprise"], n, p=[0.5, 0.35, 0.15])
    logit = (-1.2 - 0.045 * tenure + 0.35 * tickets - 0.25 * (nps - 5) + 0.004 * (spend - 120)
             + np.select([plan == "basic", plan == "enterprise"], [0.5, -0.8], 0.0))
    churn = rng.random(n) < 1 / (1 + np.exp(-logit))
    return pd.DataFrame({"customer": [f"Customer {i:04d} (sample)" for i in range(1, n + 1)], "tenure_months": tenure,
                         "monthly_spend": spend, "tickets_90d": tickets, "nps": nps, "plan": plan, "churned": churn.astype(int)})


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for name, df in (("ticket_effort.csv", ticket_effort()), ("customer_churn.csv", customer_churn())):
        df.to_csv(OUT / name, index=False)
        print(f"wrote data/{name}: {len(df)} rows, columns {list(df.columns)}")
