# PII Redaction, Retention Jobs and Audit Logs: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Set up

```powershell
uv venv; .\.venv\Scripts\Activate.ps1
uv pip install -r requirements.txt
```

## 2. Run

```powershell
python demo.py
pytest -q tests
```

## 3. PostgreSQL (optional, needs pg_cron)

```powershell
psql -d copilot -c "CREATE ROLE copilot_app LOGIN;" -c "CREATE EXTENSION IF NOT EXISTS pg_cron;"
psql -d copilot -f db/schema_pg.sql
psql -d copilot -c "CALL purge_expired();"
psql -d copilot -c "SELECT jobname, schedule FROM cron.job;"
```
