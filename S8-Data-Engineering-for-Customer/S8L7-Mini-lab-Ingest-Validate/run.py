"""Mini-lab pipeline: ingest -> clean -> validate (contract) -> quarantine -> load + upsert -> reconcile -> export -> publish.

    python run.py        (DATABASE_URL or a temporary PostgreSQL; S3 via moto unless AWS credentials are set)
"""
from __future__ import annotations

import uuid
from datetime import date
from pathlib import Path

import boto3
import polars as pl
import psycopg

import pgtemp
from data import make_crm_export
from pipeline import checks, export, extract, load, publish, transform

HERE = Path(__file__).parent


def run(url: str, s3, source: Path = HERE / "data" / "crm_export.csv", out: Path = HERE / "out") -> dict:
    if not source.exists() and source.name == "crm_export.csv":
        make_crm_export.write(source)                        # recreate the sample export (Windows-1252)
    text, encoding = extract.read_text(source)
    raw = transform.parse(text)
    df = transform.clean(raw)
    results = checks.validate(df, checks.load_contract(HERE / "contracts" / "accounts.yaml"))
    reasons: dict[int, list[str]] = {}
    for r in results:
        for i in r.failed_rows:
            reasons.setdefault(i, []).append(f"{r.expectation}({r.column})")
    bad = sorted(reasons)
    quarantine = df[bad].with_columns(pl.Series("reason", ["; ".join(reasons[i]) for i in bad], dtype=pl.String))
    good = df.with_row_index("_i").filter(~pl.col("_i").is_in(bad)).drop("_i", "original_line")
    out.mkdir(exist_ok=True)
    quarantine.write_csv(out / "quarantine.csv")
    with psycopg.connect(url) as conn:
        conn.execute((HERE / "data" / "crm_system_of_record.sql").read_text(encoding="utf-8"))
        upserted = load.upsert(conn, good)
        conn.commit()
        recon = load.reconcile(conn)
    try:
        s3.create_bucket(Bucket=export.BUCKET)                 # us-east-1 takes no LocationConstraint
    except s3.exceptions.BucketAlreadyOwnedByYou:            # second run: the bucket is already there
        pass
    uri = export.to_s3(s3, good, date(2026, 11, 30).isoformat())
    msgs = publish.messages(good, run_id=str(uuid.uuid4()))
    return {"encoding": encoding, "raw_rows": raw.height, "clean_rows": df.height, "results": results, "quarantine": quarantine,
            "good": good, "upserted": upserted, "recon": recon, "uri": uri, "messages": msgs, "sent": publish.send(msgs)}


def main() -> None:
    from moto import mock_aws
    with pgtemp.server() as url, mock_aws():
        if url is None:
            raise SystemExit("No PostgreSQL: set DATABASE_URL or pip install embedded-postgres")
        r = run(url, boto3.client("s3", region_name="us-east-1"))
    pl.Config.set_tbl_cols(8).set_tbl_width_chars(170).set_fmt_str_lengths(40)
    print(f"read {r['raw_rows']} rows ({r['encoding']}), {r['clean_rows']} after removing duplicates")
    for x in r["results"]:
        if not x.success:
            print(f"  FAIL {checks.GX_NAMES[x.expectation]} ({x.column}): {x.detail}")
    print(f"quarantined {r['quarantine'].height}:")
    print(r["quarantine"].select("account_id", "name", "reason"))
    print(f"upserted {r['upserted']} accounts:")
    print(r["good"].select("account_id", "name", "state", "zip", "email", "credit_limit", "status", "last_contact_utc"))
    print("reconciliation with crm.accounts:")
    for account, issue in r["recon"]:
        print(f"  {account}: {issue}")
    print("exported:", r["uri"])
    print(f"change messages: {len(r['messages'])} built, {r['sent']} sent (set KAFKA_BOOTSTRAP to send); first: {r['messages'][0][1]}")


if __name__ == "__main__":
    main()
