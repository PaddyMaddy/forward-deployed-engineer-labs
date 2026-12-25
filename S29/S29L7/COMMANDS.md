# A Secure Enterprise AI Portal with SSO, Roles and Tenants: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Run

```powershell
python portal_demo.py
pytest -q
```

## 2. With PostgreSQL (the row-level security database)

```powershell
uv pip install "psycopg[binary]>=3.3"
$env:DATABASE_URL='postgresql://pm_app@localhost:5432/helpdesk'
python portal_demo.py
```

If your PostgreSQL server asks for a password, add the one you set for that role to the connection string on your own machine.
