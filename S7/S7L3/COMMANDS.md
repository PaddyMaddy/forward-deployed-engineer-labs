# Reading Query Plans and Optimizing Slow Queries: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Report (starts its own database unless DATABASE_URL is set)

```bash
python explain_report.py
```

## 2. By hand in psql

```bash
\i make_big_table.sql
\timing on
EXPLAIN (ANALYZE, BUFFERS) SELECT ticket_id, priority, opened_at FROM tickets_big WHERE customer_id = 4191 AND status = 'open' ORDER BY opened_at DESC LIMIT 20;
\i fixes.sql
```

## 3. Check

```bash
pytest -q
```

## Corrections (use these instead)

These replace the matching commands above, for Windows PowerShell and for the current tool versions.

- Instead of `run Q3 (date_trunc('day', opened_at) = timestamptz '2026-06-15 00:00+00') in whatever time zone the server uses`: run SET timezone = 'UTC'; first. Date_trunc uses the session time zone; outside UTC (checked in India, +05:30) the original query matches 0 rows while the rewritten range matches 328, so the two are not equivalent.
