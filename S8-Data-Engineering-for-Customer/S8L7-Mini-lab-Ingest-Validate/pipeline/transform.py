"""Clean the CRM extract with Polars. Every rule here came from looking at real rows and asking the CRM users.

- money arrives as text with "$" and thousands commas ("$12,500.00"); quoted, because of the commas
- blanks, "N/A" and "-" all mean "no value"
- dates come as ISO (2024-03-01) or US style (02/01/2025 = February 1); impossible dates (2026-02-30) become null
  and are caught by the contract
- ZIP codes lost their leading zero when someone opened the file in Excel (2108 -> 02108)
- states are typed as names, abbreviations or USPS codes ("Colorado", "Mass.", "TX"): store the USPS code
- last contact is local time at the Austin office (America/Chicago, US Central): stored as UTC
- tacit habit: sales staff "close" an account by typing ZZZ in front of its name; we turn that into status=closed
- duplicates: the same account exported twice; keep the most recent contact
"""
from __future__ import annotations

import io

import polars as pl

NULLS = ["", "N/A", "n/a", "-", "NULL"]
STATES = {"colorado": "CO", "texas": "TX", "illinois": "IL", "washington": "WA", "arizona": "AZ", "california": "CA",
          "massachusetts": "MA", "mass.": "MA", "calif.": "CA", "wash.": "WA", "ariz.": "AZ", "ill.": "IL", "colo.": "CO"}


def parse(text: str) -> pl.DataFrame:
    df = pl.read_csv(io.StringIO(text), infer_schema=False, null_values=NULLS)
    lines = [line for line in text.splitlines()[1:] if line]                # kept as it came, for the quarantine file
    return df.with_columns(pl.Series("original_line", lines, dtype=pl.String))


def clean(df: pl.DataFrame) -> pl.DataFrame:
    s = pl.col("name").str.strip_chars()
    state = pl.col("state").str.strip_chars()
    return (
        df.with_columns(pl.exclude("original_line").str.strip_chars())
        .with_columns(
            pl.when(s.str.starts_with("ZZZ ")).then(pl.lit("closed")).otherwise(pl.lit("active")).alias("status"),
            s.str.strip_prefix("ZZZ ").alias("name"),
            pl.col("email").str.to_lowercase(),
            state.str.to_lowercase().replace_strict(STATES, default=state.str.to_uppercase()).alias("state"),
            pl.col("zip").str.zfill(5),
            pl.col("credit_limit").str.replace_all(r"[$,]", "").cast(pl.Float64),
            pl.coalesce(pl.col("created").str.strptime(pl.Date, f, strict=False) for f in ("%Y-%m-%d", "%m/%d/%Y")).alias("created"),
            pl.col("last_contact_local").str.strptime(pl.Datetime("us"), "%Y-%m-%d %H:%M")
              .dt.replace_time_zone("America/Chicago").dt.convert_time_zone("UTC").alias("last_contact_utc"),
        )
        .drop("last_contact_local")
        .sort("account_id", "last_contact_utc", descending=[False, True], nulls_last=True)
        .unique(subset="account_id", keep="first", maintain_order=True)
    )
