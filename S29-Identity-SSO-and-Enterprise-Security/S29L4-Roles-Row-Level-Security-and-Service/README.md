# Roles, Row-Level Security and Service Accounts: Exercise Files

> These files were run end to end when this course was made (November 2026) with the versions listed under Prerequisites. Newer versions usually work; if a command or output looks different, check the tool's current documentation.

## What you'll practice
Put authorization where it cannot be forgotten: roles in the API, tenant and confidentiality rules inside the database.

## What's inside
| Folder / file | What it is |
|---|---|
| `db/` | Schema, policies and sample rows |
| `setup_db.sh` | Creates the database |
| `app/` | FastAPI app and data access |
| `rls_demo.py` | RLS walkthrough |
| `tests/` | Tests |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "Authorization: RBAC, ABAC, Tenant Isolation and Service Accounts" (RBAC, ABAC, tenant isolation)
- PostgreSQL 16 or later with psql (local install, or a managed database)

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).
4. Install PostgreSQL 16 or later and make sure `psql -U postgres` works (or set PGUSER / PGHOST).
5. Run `bash setup_db.sh` (on Windows: run the three SQL files in order with psql).

## Steps (same order as the video)
1. Read the schema and the policies.
2. Run `python rls_demo.py` with the two connection strings.
3. Run `pytest -q`.
4. Start the API with DEV_AUTH=1 and try the three users.

## Expected output
```
1. paddymaddy, viewer: 2 rows
   #1 paddymaddy   internal     VPN drops every 10 minutes
   #3 paddymaddy   internal     Invoice approval email not received
2. paddymaddy, agent: 3 rows
   #1 paddymaddy   internal     VPN drops every 10 minutes
   #2 paddymaddy   confidential Payroll export job failed overnight
   #3 paddymaddy   internal     Invoice approval email not received
3. acme-sample, agent: 2 rows
   #4 acme-sample  internal     Acme (sample): printer offline on floor 3
   #5 acme-sample  confidential Acme (sample): salary file access request
4. tenant NOT set (bug in the app): 0 rows
5. insert into another tenant: new row violates row-level security policy for table "tickets"
6. paddymaddy closes acme ticket #4 -> 0 rows updated
7. service account svc_reporting (all tenants, no confidential): 3 rows
   #1 paddymaddy   internal     VPN drops every 10 minutes
   #3 paddymaddy   internal     Invoice approval email not received
   #4 acme-sample  internal     Acme (sample): printer offline on floor 3
8. service account tries to update: permission denied for table tickets

pytest -q (with both URLs set): 13 passed
```

## Troubleshooting
- Every query returns all rows -> You are connected as a superuser or a role with BYPASSRLS: use pm_app
- Every query returns 0 rows -> app.tenant_id was not set in this transaction (set_config(..., true) is per transaction)
- ERROR: role already exists -> setup_db.sh drops and recreates the roles; run it again as a superuser

## Try it yourself
- Your task from the video: add a policy so that only admins of a tenant can update confidential tickets, with a test that an agent's update of a confidential ticket changes 0 rows. Then add a second reporting account that may read only PaddyMaddy's tenant, with the policy, the grant and one test.
- Add a DELETE policy only for admins.
- Add an 'assigned_to' column and a policy so viewers see only their own tickets.

## What this lab covers
Put authorization where it cannot be forgotten: roles in the API, tenant and confidentiality rules inside the database.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Database
2. Walkthrough
3. Tests
4. API

See `CHANGES.md` for what was corrected compared with the first version of these files.
