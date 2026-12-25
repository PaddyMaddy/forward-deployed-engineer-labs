"""CSV -> Parquet with Polars: an explicit schema, a partitioned dataset, and reads that touch only what they need.

    python formats.py
"""
from __future__ import annotations

import json
import shutil
from pathlib import Path

import polars as pl

HERE = Path(__file__).parent
SCHEMA = {"ticket_id": pl.Int64, "customer": pl.String, "category": pl.Categorical, "priority": pl.String,
          "status": pl.String, "opened_at": pl.String, "updated_at": pl.String, "hours_logged": pl.Float64}


def read_csv(path: Path) -> pl.DataFrame:
    """Never let the reader guess types in a pipeline: give the schema, then parse timestamps explicitly."""
    return (pl.read_csv(path, schema=SCHEMA)
            .with_columns(pl.col("opened_at", "updated_at").str.to_datetime("%Y-%m-%dT%H:%M:%SZ", time_zone="UTC"))
            .with_columns(pl.col("opened_at").dt.date().alias("opened_date")))


def write_partitioned(df: pl.DataFrame, root: Path) -> list[str]:
    """Hive-style partitions (opened_date=2026-11-02/...) so readers can skip whole folders."""
    if root.exists():
        shutil.rmtree(root)
    df.write_parquet(root, partition_by="opened_date", compression="zstd")
    return sorted(p.relative_to(root).as_posix() for p in root.rglob("*.parquet"))


def main() -> None:
    pl.Config.set_tbl_cols(6).set_tbl_width_chars(100).set_fmt_str_lengths(22)
    src = HERE / "data" / "tickets_full.csv"
    df = read_csv(src)
    print("rows, columns:", df.shape)
    print(df.select("ticket_id", "customer", "category", "priority", "opened_at", "hours_logged").head(3))
    out = HERE / "lake" / "tickets"
    files = write_partitioned(df, out)
    pq_bytes = sum(p.stat().st_size for p in out.rglob("*.parquet"))
    json_path = HERE / "lake" / "tickets.jsonl"
    df.write_ndjson(json_path)
    print(f"CSV {src.stat().st_size:,} bytes | JSON lines {json_path.stat().st_size:,} bytes | Parquet (zstd, {len(files)} files) {pq_bytes:,} bytes")
    # lazy scan: only the needed columns and partitions are read (projection + predicate pushdown)
    q = (pl.scan_parquet(out, hive_partitioning=True)
         .filter(pl.col("opened_date").is_between(pl.date(2026, 11, 15), pl.date(2026, 11, 17)))
         .group_by("priority").agg(pl.len().alias("tickets")).sort("priority"))
    print(q.explain(optimized=True))
    print(q.collect())
    print("schema from Parquet:", json.dumps({k: str(v) for k, v in pl.read_parquet_schema(next(out.rglob('*.parquet'))).items()}))


if __name__ == "__main__":
    main()
