"""Expectation-style data quality checks on a Polars DataFrame, driven by a YAML data contract.

The names mirror Great Expectations (GX Core) expectations, e.g. column_values_not_null ->
expect_column_values_to_not_be_null, so the same contract can later run in GX unchanged in meaning.
Each check returns the failing row indices, so the pipeline can quarantine exactly those rows.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import polars as pl
import yaml

GX_NAMES = {"row_count_between": "expect_table_row_count_to_be_between",
            "column_values_not_null": "expect_column_values_to_not_be_null",
            "column_values_unique": "expect_column_values_to_be_unique",
            "column_values_in_set": "expect_column_values_to_be_in_set",
            "column_values_between": "expect_column_values_to_be_between",
            "column_values_match_regex": "expect_column_values_to_match_regex"}


@dataclass
class Result:
    expectation: str
    column: str | None
    success: bool
    blocking: bool
    failed_rows: list[int] = field(default_factory=list)
    detail: str = ""


def _rows(df: pl.DataFrame, mask: pl.Expr) -> list[int]:
    return df.with_row_index("_i").filter(mask)["_i"].to_list()


def run_check(df: pl.DataFrame, c: dict) -> Result:
    kind, col, blocking = c["expect"], c.get("column"), c.get("blocking", False)
    if kind == "row_count_between":
        ok = c["min"] <= df.height <= c["max"]
        return Result(kind, None, ok, blocking, [], f"{df.height} rows")
    v = pl.col(col)
    blank = v.is_null() | (v.cast(pl.String).str.strip_chars() == "")
    mask = {
        "column_values_not_null": blank,
        "column_values_unique": v.is_duplicated() & ~v.is_first_distinct(),
        "column_values_in_set": ~blank & ~v.is_in(c.get("values", [])),
        "column_values_between": ~v.is_between(c.get("min"), c.get("max")),
        "column_values_match_regex": ~v.cast(pl.String).str.contains(c.get("regex", "")),
    }[kind]
    bad = _rows(df, mask)
    examples = df[bad][col].head(3).to_list() if bad else []
    return Result(kind, col, not bad, blocking, bad, f"{len(bad)} unexpected" + (f", e.g. {examples}" if bad else ""))


def load_contract(path: Path) -> dict:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def validate(df: pl.DataFrame, contract: dict) -> list[Result]:
    return [run_check(df, c) for c in contract["checks"]]
