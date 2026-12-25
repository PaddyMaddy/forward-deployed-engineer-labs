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
