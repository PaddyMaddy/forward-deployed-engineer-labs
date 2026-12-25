"""The same CSV -> partitioned Parquet step with pandas (and pyarrow), for teams that standardise on pandas.

    python pandas_version.py
"""
from __future__ import annotations

import shutil
from pathlib import Path

import pandas as pd

HERE = Path(__file__).parent
DTYPES = {"ticket_id": "int64", "customer": "string", "category": "category", "priority": "string",
          "status": "string", "hours_logged": "float64"}


def read_csv(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path, dtype=DTYPES)
    for col in ("opened_at", "updated_at"):
        df[col] = pd.to_datetime(df[col], format="%Y-%m-%dT%H:%M:%SZ", utc=True)
    df["opened_date"] = df["opened_at"].dt.date.astype("string")
    return df


def main() -> None:
    df = read_csv(HERE / "data" / "tickets_full.csv")
    print(df.dtypes.to_string())
    out = HERE / "lake" / "tickets_pandas"
    if out.exists():
        shutil.rmtree(out)
    df.to_parquet(out, partition_cols=["opened_date"], compression="zstd", engine="pyarrow")
    week = pd.read_parquet(out, columns=["priority"], filters=[("opened_date", "in", ["2026-11-15", "2026-11-16", "2026-11-17"])])
    print(week.groupby("priority").size().rename("tickets").to_string())


if __name__ == "__main__":
    main()
