import json
from pathlib import Path

import boto3
import polars as pl
import pytest
from moto import mock_aws

import formats
import incremental
import object_store

ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture
def source():
    return formats.read_csv(ROOT / "data" / "tickets_full.csv")


def test_schema_is_explicit(source):
    assert source.schema["opened_at"] == pl.Datetime("us", "UTC")
    assert source.schema["category"] == pl.Categorical and source.height == 200


def test_partitions_and_pushdown(source, tmp_path):
    files = formats.write_partitioned(source, tmp_path / "t")
    assert len(files) == 28 and files[0] == "opened_date=2026-11-01/00000000.parquet"
    q = (pl.scan_parquet(tmp_path / "t", hive_partitioning=True)
         .filter(pl.col("opened_date").is_between(pl.date(2026, 11, 15), pl.date(2026, 11, 17)))
         .group_by("priority").agg(pl.len().alias("tickets")).sort("priority"))
    assert "PROJECT 2/9 COLUMNS" in q.explain()
    assert q.collect().rows() == [("P1", 8), ("P2", 7), ("P3", 7)]


def test_s3_landing_with_moto(source, tmp_path):
    formats.write_partitioned(source, tmp_path / "t")
    with mock_aws():
        s3 = boto3.client("s3", region_name="us-east-1")
        object_store.run(s3, tmp_path / "t")
        keys = [o["Key"] for o in s3.list_objects_v2(Bucket=object_store.BUCKET)["Contents"]]
        assert len(keys) == 28 and all(k.startswith("raw/tickets/opened_date=2026-11-") for k in keys)
        assert object_store.read_partition(s3, keys[0]).height > 0


def test_watermark_load_takes_only_new_rows_but_misses_deletes(source, tmp_path):
    state = tmp_path / "wm.json"
    target, n1 = incremental.watermark_load(source.clear(), source, state)
    target, n2 = incremental.watermark_load(target, source, state)
    assert (n1, n2) == (200, 0) and json.loads(state.read_text()) == {"updated_at": "2026-11-28T21:30:00Z"}
    deleted_at_source = source.filter(pl.col("ticket_id") != 5010)
    target, n3 = incremental.watermark_load(target, deleted_at_source, state)
    assert n3 == 0 and target.filter(pl.col("ticket_id") == 5010).height == 1      # the delete is invisible


def test_cdc_applies_in_order_and_is_idempotent(source):
    events = [json.loads(line) for line in (ROOT / "data" / "changes.jsonl").read_text().splitlines()]
    target, lsn, stats = incremental.apply_cdc(source, events, applied_lsn=100)
    assert (lsn, stats) == (104, {"applied": 4, "skipped": 1})
    assert target.filter(pl.col("ticket_id") == 5010).height == 0
    assert target.filter(pl.col("ticket_id") == 5201).select("status", "priority").row(0) == ("in_progress", "P1")
    again, _, stats2 = incremental.apply_cdc(target, events, applied_lsn=lsn)
    assert again.equals(target) and stats2 == {"applied": 0, "skipped": 5}
