# Roles, Row-Level Security and Service Accounts: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Database

```powershell
.\setup_db.ps1
```

## 2. Walkthrough

```powershell
$env:DATABASE_URL='postgresql://pm_app@localhost:5432/helpdesk'
$env:SVC_DATABASE_URL='postgresql://pm_svc_reporting@localhost:5432/helpdesk'
python rls_demo.py
```

## 3. Tests

```powershell
pytest -q
```

## 4. API

```powershell
$env:DEV_AUTH='1'; uvicorn app.main:app --port 8000
curl.exe -H "X-Dev-User: guest" http://127.0.0.1:8000/tickets
curl.exe -X POST -H "X-Dev-User: guest" http://127.0.0.1:8000/tickets/1/close
```

If your PostgreSQL server asks for a password, add the one you set for that role to the connection string on your own machine.
