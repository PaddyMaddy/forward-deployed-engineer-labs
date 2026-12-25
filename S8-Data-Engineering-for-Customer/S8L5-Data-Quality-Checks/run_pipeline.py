"""Daily time-entry pipeline: read with a schema, validate against the contract, quarantine bad rows,
stage the good rows in PostgreSQL, reconcile with the billing system of record, and write a lineage event.

    python run_pipeline.py        (DATABASE_URL, or a temporary PostgreSQL started by pgtemp.py)
"""
from __future__ import annotations

from pathlib import Path

import polars as pl
import psycopg

import checks
import lineage
import pgtemp
import reconcile

HERE = Path(__file__).parent
SCHEMA = {"entry_id": pl.String, "ticket_id": pl.Int64, "agent": pl.String, "hours": pl.Float64, "entry_date": pl.Date}


def run(url: str, source: Path = HERE / "data" / "time_entries_extract.csv", out: Path = HERE / "out") -> dict:
    df = pl.read_csv(source, schema=SCHEMA)
    contract = checks.load_contract(HERE / "contracts" / "time_entries.yaml")
    results = checks.validate(df, contract)
    if any(r.blocking and not r.success for r in results):
        raise SystemExit("blocking check failed: " + "; ".join(r.expectation for r in results if r.blocking and not r.success))
    reasons: dict[int, list[str]] = {}
    for r in results:
        for i in r.failed_rows:
            reasons.setdefault(i, []).append(f"{r.expectation}({r.column})")
    bad = sorted(reasons)
    quarantine = df[bad].with_columns(pl.Series("reason", ["; ".join(reasons[i]) for i in bad]))
    good = df.with_row_index("_i").filter(~pl.col("_i").is_in(bad)).drop("_i")
    out.mkdir(exist_ok=True)
    quarantine.write_csv(out / "quarantine.csv")
    with psycopg.connect(url, autocommit=True) as conn:
        conn.execute((HERE / "data" / "system_of_record.sql").read_text(encoding="utf-8"))
        staged = reconcile.stage(conn, good)
        recon = reconcile.reconcile(conn)
    event = lineage.run_event(source, results, {"staging_time_entries": staged, "quarantine": quarantine.height},
                              {k: str(v) for k, v in SCHEMA.items()})
    lineage.write(event, out / "lineage")
    return {"results": results, "quarantine": quarantine, "staged": staged, "recon": recon, "event": event}


def main() -> None:
    with pgtemp.server() as url:
        if url is None:
            raise SystemExit("No PostgreSQL: set DATABASE_URL or pip install embedded-postgres")
        r = run(url)
    print("Data quality (contract time_entries.yaml):")
    for x in r["results"]:
        print(f"  {'PASS' if x.success else 'FAIL'}  {checks.GX_NAMES[x.expectation]:42} {x.column or '':10} {x.detail}")
    print(f"Quarantined {r['quarantine'].height} rows -> out/quarantine.csv; staged {r['staged']} rows")
    print(r["quarantine"].select("entry_id", "agent", "hours", "reason"))
    print("Reconciliation with billing.time_entries:")
    for side, rows, hours in r["recon"]["totals"]:
        print(f"  {side:17} {rows:>3} rows {hours:>6} hours")
    for row in r["recon"]["by_day"]:
        print(f"  day {row[0]}: system of record {row[1]} h, extract {row[2]} h")
    for row in r["recon"]["rows"]:
        print(f"  {row[0]}: {row[1]} (system of record {row[2]}, extract {row[3]})")
    print("Lineage event:", r["event"]["job"]["name"], r["event"]["eventType"],
          "inputs sha256", r["event"]["inputs"][0]["inputFacets"]["sha256"][:12])


if __name__ == "__main__":
    main()
