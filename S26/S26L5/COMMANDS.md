# Tenant Isolation, Tool Allowlists and Tool Authorization: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Set up

```powershell
uv venv; .\.venv\Scripts\Activate.ps1
uv pip install -r requirements.txt
```

## 2. Run (no database server needed)

```powershell
python run_scenarios.py
pytest -q tests
```

## 3. PostgreSQL + pgvector (optional)

```powershell
docker cp db/schema.sql pm-copilot-db:/tmp/schema.sql; docker exec pm-copilot-db psql -U postgres -d copilot -f /tmp/schema.sql
$env:ADMIN_DATABASE_URL='postgresql://postgres@localhost:5432/copilot'
python db/load_pg.py
$env:DATABASE_URL='postgresql://copilot_app@localhost:5432/copilot'
python db/retrieve_pg.py paddymaddy 'all-staff,finance' "payroll salary file"
```
