"""Land Parquet files in object storage (Amazon S3) with a predictable key layout, then list and read them back.

    python object_store.py      no AWS account needed: without AWS credentials it runs against moto, a local S3 emulator

Layout: s3://paddymaddy-lake/raw/tickets/opened_date=YYYY-MM-DD/part-0.parquet  (raw = as received; curated = cleaned)
"""
from __future__ import annotations

import io
import os
from pathlib import Path

import boto3
import polars as pl

BUCKET = "paddymaddy-lake"


def upload_partitions(s3, local_root: Path, prefix: str = "raw/tickets") -> list[str]:
    keys = []
    for f in sorted(local_root.rglob("*.parquet")):
        key = f"{prefix}/{f.parent.name}/part-0.parquet"
        s3.upload_file(str(f), BUCKET, key, ExtraArgs={"ServerSideEncryption": "AES256", "ContentType": "application/vnd.apache.parquet"})
        keys.append(key)
    return keys


def read_partition(s3, key: str) -> pl.DataFrame:
    body = s3.get_object(Bucket=BUCKET, Key=key)["Body"].read()
    return pl.read_parquet(io.BytesIO(body))


def run(s3, local_root: Path) -> None:
    s3.create_bucket(Bucket=BUCKET)                 # us-east-1 takes no LocationConstraint
    s3.put_public_access_block(Bucket=BUCKET, PublicAccessBlockConfiguration={
        "BlockPublicAcls": True, "IgnorePublicAcls": True, "BlockPublicPolicy": True, "RestrictPublicBuckets": True})
    keys = upload_partitions(s3, local_root)
    print(f"uploaded {len(keys)} objects, first: s3://{BUCKET}/{keys[0]}")
    listed = s3.list_objects_v2(Bucket=BUCKET, Prefix="raw/tickets/opened_date=2026-11-1")
    print("objects for 2026-11-10..19:", listed["KeyCount"])
    df = read_partition(s3, "raw/tickets/opened_date=2026-11-15/part-0.parquet")
    head = s3.head_object(Bucket=BUCKET, Key="raw/tickets/opened_date=2026-11-15/part-0.parquet")
    print(f"read back {df.height} rows; encryption={head['ServerSideEncryption']}")


def main() -> None:
    import formats
    root = Path(__file__).parent / "lake" / "tickets"
    formats.write_partitioned(formats.read_csv(Path(__file__).parent / "data" / "tickets_full.csv"), root)
    if os.getenv("AWS_PROFILE") or os.getenv("AWS_ACCESS_KEY_ID"):
        run(boto3.client("s3", region_name="us-east-1"), root)        # your real account: costs a few cents
    else:
        from moto import mock_aws
        with mock_aws():
            print("(no AWS credentials: using moto's in-memory S3)")
            run(boto3.client("s3", region_name="us-east-1"), root)


if __name__ == "__main__":
    main()
