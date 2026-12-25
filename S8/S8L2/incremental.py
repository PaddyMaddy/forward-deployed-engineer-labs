"""Two ways to keep a copy of a source table up to date without reloading everything.

1. Watermark (incremental) load: take rows with updated_at > the last watermark, upsert them, save the new watermark.
   Simple; misses deletes and needs a reliable updated_at.
2. Change data capture (CDC): apply the source's ordered change log (create/update/delete with a log sequence
   number, LSN). Sees deletes; must be idempotent because a log is often delivered more than once.

    python incremental.py
"""
from __future__ import annotations

import json
from pathlib import Path

import polars as pl

import formats

HERE = Path(__file__).parent


def watermark_load(target: pl.DataFrame, source: pl.DataFrame, state: Path) -> tuple[pl.DataFrame, int]:
    """Upsert source rows changed since the stored watermark; returns the new target and the number of rows taken."""
    last = json.loads(state.read_text())["updated_at"] if state.exists() else "1970-01-01T00:00:00Z"
    since = pl.lit(last).str.to_datetime("%Y-%m-%dT%H:%M:%SZ", time_zone="UTC")
    changed = source.filter(pl.col("updated_at") > since)
    if changed.height:
        target = pl.concat([target.join(changed.select("ticket_id"), on="ticket_id", how="anti"), changed]).sort("ticket_id")
        state.write_text(json.dumps({"updated_at": changed["updated_at"].max().strftime("%Y-%m-%dT%H:%M:%SZ")}))
    return target, changed.height


def apply_cdc(target: pl.DataFrame, events: list[dict], applied_lsn: int) -> tuple[pl.DataFrame, int, dict]:
    """Apply create/update/delete events in LSN order; events at or below applied_lsn are skipped (idempotent)."""
    rows = {r["ticket_id"]: r for r in target.to_dicts()}
    stats = {"applied": 0, "skipped": 0}
    for e in sorted(events, key=lambda e: e["lsn"]):
        if e["lsn"] <= applied_lsn:
            stats["skipped"] += 1
            continue
        key = (e["after"] or e["before"])["ticket_id"]
        if e["op"] == "d":
            rows.pop(key, None)
        else:                                               # c (create) or u (update: only changed columns are sent)
            rows[key] = {**rows.get(key, {}), **e["after"]}
        applied_lsn = e["lsn"]
        stats["applied"] += 1
    return _to_frame(rows, target.schema), applied_lsn, stats


def _to_frame(rows: dict, schema: pl.Schema) -> pl.DataFrame:
    """Rows from the change log carry ISO strings: parse them back to the target's types."""
    fixed = []
    for r in rows.values():
        r = dict(r)
        for col in ("opened_at", "updated_at"):
            if isinstance(r.get(col), str):
                r[col] = pl.Series([r[col]]).str.to_datetime("%Y-%m-%dT%H:%M:%SZ", time_zone="UTC")[0]
        if "opened_date" in schema and r.get("opened_date") is None and r.get("opened_at") is not None:
            r["opened_date"] = r["opened_at"].date()
        fixed.append(r)
    return pl.DataFrame(fixed, schema=schema).sort("ticket_id")


def main() -> None:
    state = HERE / "lake" / "watermark.json"
    state.parent.mkdir(exist_ok=True)
    state.unlink(missing_ok=True)
    source = formats.read_csv(HERE / "data" / "tickets_full.csv")
    target = source.clear()
    target, n = watermark_load(target, source, state)
    print(f"watermark load #1: {n} rows, watermark now {json.loads(state.read_text())['updated_at']}")
    target, n = watermark_load(target, source, state)
    print(f"watermark load #2 (nothing changed): {n} rows")

    events = [json.loads(line) for line in (HERE / "data" / "changes.jsonl").read_text().splitlines()]
    target, lsn, stats = apply_cdc(target, events, applied_lsn=100)
    print(f"CDC: {stats}, applied up to LSN {lsn}, rows now {target.height}")
    print("  5003:", target.filter(pl.col("ticket_id") == 5003).select("status", "hours_logged").row(0))
    print("  5201:", target.filter(pl.col("ticket_id") == 5201).select("status", "priority").row(0))
    print("  5010 deleted:", target.filter(pl.col("ticket_id") == 5010).height == 0)
    again, _, stats2 = apply_cdc(target, events, applied_lsn=lsn)
    print(f"CDC replay of the same log: {stats2}, unchanged: {again.equals(target)}")


if __name__ == "__main__":
    main()
