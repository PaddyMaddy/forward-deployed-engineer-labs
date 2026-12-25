"""Validate the migration: every legacy row converted with the SAME rules must equal the target row.
Counts, missing and extra keys, and field-level differences; exit code 1 when anything differs (use it as the
cutover gate).

    python -m validate.reconcile
"""
from __future__ import annotations

import os
import sys

import psycopg
from psycopg.rows import dict_row

from cdc.transform import convert

FIELDS = ("name", "status", "credit_limit", "customer_since")


def compare(source_rows: list[dict], target_rows: list[dict]) -> dict:
    src = {r["id"]: r for r in map(convert, source_rows)}
    tgt = {r["id"]: r for r in target_rows}
    diffs = [(k, f, src[k][f], tgt[k][f]) for k in sorted(src.keys() & tgt.keys()) for f in FIELDS if src[k][f] != tgt[k][f]]
    return {"source": len(src), "target": len(tgt), "missing": sorted(src.keys() - tgt.keys()),
            "extra": sorted(tgt.keys() - src.keys()), "diffs": diffs}


def fetch() -> tuple[list[dict], list[dict]]:
    with psycopg.connect(os.getenv("LEGACY_URL", "postgresql://postgres:change-me-locally@localhost:5433/legacy"), row_factory=dict_row) as s, \
         psycopg.connect(os.getenv("TARGET_URL", "postgresql://postgres:change-me-locally@localhost:5434/crm"), row_factory=dict_row) as t:
        return (s.execute("SELECT * FROM legacy.custmast").fetchall(),
                t.execute("SELECT id, name, status, credit_limit, customer_since FROM crm.customer").fetchall())


if __name__ == "__main__":
    r = compare(*fetch())
    ok = not (r["missing"] or r["extra"] or r["diffs"])
    print(f"source {r['source']} rows, target {r['target']} rows, missing {r['missing']}, extra {r['extra']}, field diffs {len(r['diffs'])}")
    for d in r["diffs"][:10]:
        print("  diff:", d)
    print("RECONCILED: ready for cutover" if ok else "NOT RECONCILED: do not cut over")
    sys.exit(0 if ok else 1)
