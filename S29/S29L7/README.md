# A Secure Enterprise AI Portal with SSO, Roles and Tenants: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match Microsoft Entra ID / Okta and PostgreSQL as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Assemble SSO, roles, tenant isolation, permission-aware AI answers, service keys and audit into one portal.

## What's inside
| Folder / file | What it is |
|---|---|
| `portal/` | The portal API |
| `local_idp/` | Local token issuer for practice |
| `db/` | PostgreSQL RLS scripts |
| `data/` | Sample documents |
| `portal_demo.py` | Walkthrough |
| `tests/` | Tests |
| `.env.example` | Placeholders |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lectures "SSO with Microsoft Entra ID and JWT Validation", "Roles, Row-Level Security and Service Accounts", "Permission-Aware AI Access, Key Rotation and Audit Trails"

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).

## Steps (same order as the video)
1. Run `python portal_demo.py`.
2. Read why each person gets what they get.
3. Run `pytest -q`.
4. Optional: point DATABASE_URL at the database of the lecture "Roles, Row-Level Security and Service Accounts".

## Expected output
```
paddy (finance, agent+admin)       /ask payroll export -> 200 ['PM-FIN-102']
                                   /tickets            -> 200 [1, 2]
maddy (support)                    /ask payroll export -> 200 []
                                   /tickets            -> 403 missing app role Portal.Agent
acme.user (Acme tenant, finance)   /ask payroll export -> 200 ['ACME-FIN-502']
                                   /tickets            -> 200 [3]
stranger (tenant not onboarded)    /ask payroll export -> 401 tenant not onboarded
                                   /tickets            -> 401 tenant not onboarded
service account /reports/counts -> {'acme-sample': 1, 'paddymaddy': 2}
wrong key                       -> 401
admin /admin/audit              -> {'chain_ok': True, 'first_bad_line': None}
```

## Troubleshooting
- Every user gets 401 'tenant not onboarded' -> Add the tenant id (tid) to TENANTS only after the customer's admin has consented
- Answers include another tenant's text -> The retriever must filter by tenant before ranking; check the document 'tenant' field

## Try it yourself
- Your task from the video: onboard a third sample tenant with its own documents and one ticket, add a `Portal.Auditor` role that may call the admin audit but not tickets, and build the per-tenant validator from a configuration file at startup. Write one test for each.
- Add a third tenant and onboard it.
- Return 404 instead of 403 for tickets of other tenants and discuss why.

## What this lab covers
Assemble SSO, roles, tenant isolation, permission-aware AI answers, service keys and audit into one portal.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Run
2. With PostgreSQL (the row-level security database)

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- A step that needs an account, a paid resource, a live service or other people that are not part of the exercise files

See `CHANGES.md` for what was corrected compared with the first version of these files.
