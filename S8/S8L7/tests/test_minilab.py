from pathlib import Path

import boto3
import polars as pl
import pytest
from moto import mock_aws

import run
from data import make_crm_export
from pipeline import extract, publish, transform

ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture
def clean(tmp_path):
    text, enc = extract.read_text(make_crm_export.write(tmp_path / "crm_export.csv"))
    assert enc == "cp1252"
    return transform.clean(transform.parse(text))


def test_encoding_detection(tmp_path):
    for data, expected in ((b"\xef\xbb\xbfa;b\n", "utf-8-sig"), ("a;é\n".encode(), "utf-8"), ("a;é\n".encode("cp1252"), "cp1252")):
        p = tmp_path / "f.csv"
        p.write_bytes(data)
        assert extract.read_text(p)[1] == expected


def test_cleaning_rules(clean):
    row = {r["account_id"]: r for r in clean.to_dicts()}
    assert clean.height == 8                                         # duplicate A-1002 removed
    assert row["A-1002"]["name"] == "Jose Ramirez (sample)"          # the latest export wins
    assert row["A-1001"]["email"] == "ap@example.com" and row["A-1001"]["credit_limit"] == 12500.0
    assert row["A-1004"]["status"] == "closed" and row["A-1004"]["name"] == "Kite Logistics (sample)"   # the ZZZ habit
    assert (row["A-1005"]["state"], row["A-1005"]["zip"]) == ("MA", "02108") and row["A-1005"]["email"] is None
    assert row["A-1001"]["state"] == "CO" and row["A-1006"]["state"] == "TX"
    assert str(row["A-1003"]["created"]) == "2023-06-15" and row["A-1007"]["created"] is None            # 30 Feb
    assert str(row["A-1001"]["last_contact_utc"]) == "2026-11-27 20:05:00+00:00"            # 14:05 Central = 20:05 UTC


def test_end_to_end(tmp_path, pg_url):
    with mock_aws():
        s3 = boto3.client("s3", region_name="us-east-1")
        r = run.run(pg_url, s3, out=tmp_path / "out")
        obj = s3.get_object(Bucket="paddymaddy-lake", Key="curated/crm_accounts/run_date=2026-11-30/accounts.parquet")
        assert pl.read_parquet(obj["Body"].read()).height == 5
    assert r["quarantine"]["account_id"].to_list() == ["A-1006", "A-1007", None]
    no_id = r["quarantine"].row(2, named=True)                       # the CRM owner finds it by name, in the original line
    assert no_id["original_line"] == ",Prairie Dental Group (sample),TX,73301,x@example.com,$100.00,2026-01-01,2026-11-26 07:15"
    assert "original_line" in (tmp_path / "out" / "quarantine.csv").read_text(encoding="utf-8").splitlines()[0]
    assert r["upserted"] == 5
    assert r["recon"] == [("A-1002", "differs: name"), ("A-1003", "differs: credit_limit"),
                          ("A-1006", "missing_in_extract"), ("A-1008", "missing_in_extract")]
    assert r["sent"] == 0 and len(r["messages"]) == 5


def test_rerun_is_idempotent(tmp_path, pg_url):
    with mock_aws():
        s3 = boto3.client("s3", region_name="us-east-1")
        first = run.run(pg_url, s3, out=tmp_path / "a")
        second = run.run(pg_url, s3, out=tmp_path / "b")
    assert first["recon"] == second["recon"] and second["upserted"] == 5


def test_change_messages_are_keyed_by_account(clean):
    msgs = publish.messages(clean.head(2), run_id="r1")
    assert [k for k, _ in msgs] == ["A-1001", "A-1002"] and '"status": "active"' in msgs[0][1]
