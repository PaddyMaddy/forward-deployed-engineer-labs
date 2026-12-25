"""Write the curated accounts as Parquet to the data lake (S3). Without AWS credentials: moto's local S3."""
from __future__ import annotations

import io

import polars as pl

BUCKET = "paddymaddy-lake"


def to_s3(s3, df: pl.DataFrame, run_date: str) -> str:
    buf = io.BytesIO()
    df.write_parquet(buf, compression="zstd")
    key = f"curated/crm_accounts/run_date={run_date}/accounts.parquet"
    s3.put_object(Bucket=BUCKET, Key=key, Body=buf.getvalue(), ServerSideEncryption="AES256")
    return f"s3://{BUCKET}/{key}"
