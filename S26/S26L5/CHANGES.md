# Changes to these exercise files

- `COMMANDS.md`: `uv venv && source .venv/bin/activate` is now `uv venv; .\.venv\Scripts\Activate.ps1`. Windows PowerShell 5.1 has no && or source; venv activation uses Scripts\Activate.ps1.
- `COMMANDS.md`: `psql -U postgres -d copilot -f db/schema.sql` is now `docker cp db/schema.sql pm-copilot-db:/tmp/schema.sql; docker exec pm-copilot-db psql -U postgres -d copilot -f /tmp/schema.sql`. The lab machine has no PostgreSQL server or psql; both run in a local pgvector container.
- `COMMANDS.md`: `export ADMIN_DATABASE_URL=postgresql://postgres@localhost:5432/copilot` is now `$env:ADMIN_DATABASE_URL='postgresql://postgres@localhost:5432/copilot'`. PowerShell has no export.
- `COMMANDS.md`: `export DATABASE_URL=postgresql://copilot_app@localhost:5432/copilot` is now `$env:DATABASE_URL='postgresql://copilot_app@localhost:5432/copilot'`. PowerShell has no export.
- `COMMANDS.md`: `python db/retrieve_pg.py paddymaddy all-staff,finance "payroll salary file"` is now `python db/retrieve_pg.py paddymaddy 'all-staff,finance' "payroll salary file"`. PowerShell splits an unquoted comma list into two arguments.
