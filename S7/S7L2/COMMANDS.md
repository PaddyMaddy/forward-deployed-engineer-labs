# Joins, Aggregations, CTEs and Window Functions in PostgreSQL: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Start a database (skip if you have DATABASE_URL)

```bash
python pgtemp.py
```

## 2. Load and query (second terminal; use the psql path printed above if psql is not on PATH)

```bash
# Use this instead: set DATABASE_URL to the URL that pgtemp.py prints, and add the bundled pginstall/bin folder to PATH if psql is not installed (Psql and DATABASE_URL are not set up by the commands as written)
# (bash form, not for Windows PowerShell) psql "$DATABASE_URL" -f schema.sql -f seed.sql
psql "$DATABASE_URL"
\i queries/01_filter_sort.sql
\i queries/02_joins.sql
\i queries/03_aggregations.sql
\i queries/04_subqueries_ctes.sql
\i queries/05_window_functions.sql
```

## 3. Check

```bash
pytest -q
```
