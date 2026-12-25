"""Two years of daily ticket volume for the PaddyMaddy service desk (sample data, fixed seed):
trend + weekly pattern (quiet weekends) + a yearly bump + noise."""
from pathlib import Path

import numpy as np
import pandas as pd

rng = np.random.default_rng(7)
days = pd.date_range("2024-12-01", "2026-11-29", freq="D")
t = np.arange(len(days))
weekly = np.array([1.15, 1.10, 1.05, 1.0, 0.95, 0.45, 0.40])[days.day_of_week]
yearly = 1 + 0.15 * np.sin(2 * np.pi * (days.day_of_year - 60) / 365.25)
volume = (180 + 0.08 * t) * weekly * yearly + rng.normal(0, 8, len(days))
df = pd.DataFrame({"date": days.date, "tickets": volume.round().astype(int)})

if __name__ == "__main__":
    out = Path(__file__).parent / "data"
    out.mkdir(exist_ok=True)
    df.to_csv(out / "daily_tickets.csv", index=False)
    print(f"wrote data/daily_tickets.csv: {len(df)} days, {df.tickets.min()}-{df.tickets.max()} tickets per day")
