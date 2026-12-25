# Reading Query Plans and Optimizing Slow Queries: Exercise Files

> These files were run end to end when this course was made (November 2026) with the versions listed under Prerequisites. Newer versions usually work; if a command or output looks different, check the tool's current documentation.

## What you'll practice
Find why a query is slow from its plan and fix it with the right index or a rewrite.

## What's inside
| Folder / file | What it is |
|---|---|
| `make_big_table.sql` | 100,000 sample tickets |
| `slow_queries.sql` | Three slow queries |
| `fixes.sql` | The indexes that fix them |
| `explain_report.py` | Before/after plan report from EXPLAIN (ANALYZE, BUFFERS) |
| `pgtemp.py` | Throwaway PostgreSQL |
| `conftest.py` | pytest fixture |
| `test_plans.py` | Plans must switch to indexes |
| `requirements.txt` | Packages |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "Joins, Aggregations, CTEs and Window Functions in PostgreSQL"

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).
4. Have a PostgreSQL: your own server or `docker run -d -p 5432:5432 -e POSTGRES_PASSWORD=change-me postgres:18` and then `DATABASE_URL=postgresql://postgres:change-me@localhost:5432/postgres`, or nothing at all: with the embedded-postgres package installed, `pgtemp.py` starts a temporary server by itself.

## Steps (same order as the video)
1. Build the big table.
2. EXPLAIN (ANALYZE, BUFFERS) each slow query and read the plan.
3. Apply one fix at a time and EXPLAIN again.
4. Run `python explain_report.py` and `pytest -q`.

## Expected output
```
Q1  before: Seq Scan  (2011 buffers, 12.74 ms, 20.0 rows)
    after:  Bitmap Heap Scan + Bitmap Index Scan (tickets_big_customer_status_opened)  (23 buffers, 0.5 ms, 20.0 rows)
Q2  before: Seq Scan  (2011 buffers, 22.24 ms, 20.0 rows)
    after:  Bitmap Heap Scan + Bitmap Index Scan (tickets_big_lower_email)  (22 buffers, 0.05 ms, 20.0 rows)
Q3  before: Seq Scan  (2011 buffers, 23.88 ms, 1.0 rows)
    after:  Index Only Scan (tickets_big_opened)  (9 buffers, 0.1 ms, 1.0 rows)

(psql, Q1 before the index)
 Limit  (cost=3511.01..3511.02 rows=2 width=15) (actual time=14.234..14.237 rows=20.00 loops=1)
   Buffers: shared hit=867 read=1147
   ->  Sort  (cost=3511.01..3511.02 rows=2 width=15) (actual time=14.232..14.234 rows=20.00 loops=1)
         Sort Key: opened_at DESC
         Sort Method: quicksort  Memory: 25kB
         ->  Seq Scan on tickets_big  (cost=0.00..3511.00 rows=2 width=15) (actual time=0.163..14.186 rows=20.00 loops=1)
               Filter: ((customer_id = 4191) AND (status = 'open'::text))
               Rows Removed by Filter: 99980
 Execution Time: 14.255 ms
```

## Troubleshooting
- No PostgreSQL: set DATABASE_URL or pip install embedded-postgres -> Install the requirements (embedded-postgres is in them) or point DATABASE_URL at a server you have
- Windows: initdb 'Permission denied' when running as Administrator -> Run from a normal user account (PostgreSQL refuses to run with admin rights)
- Your times differ -> They always do (machine, cache): compare plan shapes and buffers, not milliseconds
- The planner still picks a Seq Scan after the index -> Run ANALYZE; on a tiny table a sequential scan is cheaper and correct

## Try it yourself
- The estimate for Q1 is 2 rows but 20 come back: try `CREATE STATISTICS tickets_big_cust_status (dependencies) ON customer_id, status FROM tickets_big; ANALYZE tickets_big;` and compare.
- Make Q1's index cover the selected columns with INCLUDE (priority) and look for an Index Only Scan.

## What this lab covers
Find why a query is slow from its plan and fix it with the right index or a rewrite.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Report (starts its own database unless DATABASE_URL is set)
2. By hand in psql
3. Check
4. Corrections (use these instead)

See `CHANGES.md` for what was corrected compared with the first version of these files.
