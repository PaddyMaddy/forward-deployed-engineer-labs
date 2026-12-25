# Changes to these exercise files

- `COMMANDS.md`: `bash setup_db.sh` is now `.\setup_db.ps1`. Windows PowerShell has no bash script support here; setup_db.ps1 does the same steps (psql, or the container pm-helpdesk-db).
- `COMMANDS.md`: `export DATABASE_URL=...; export SVC_DATABASE_URL=...` is now `$env:DATABASE_URL='<same URL>'; $env:SVC_DATABASE_URL='<same URL>'`. PowerShell sets environment variables with $env:.
- `COMMANDS.md`: `DEV_AUTH=1 uvicorn app.main:app --port 8000` is now `$env:DEV_AUTH='1'; uvicorn app.main:app --port 8000`. PowerShell has no inline variable prefix.
- `COMMANDS.md`: `curl -H ... / curl -X POST -H ...` is now `curl.exe -H ... / curl.exe -X POST -H ...`. Curl is Invoke-WebRequest in PowerShell 5.1.
- `requirements.txt`: `(no httpx2 line)` is now `httpx2`. The current Starlette test client needs httpx2; without it pytest stops while collecting tests/test_rbac.py.
- Sample database passwords are replaced by `<choose-a-local-password>`; choose your own before running.
