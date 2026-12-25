# Tenant Isolation, Tool Allowlists and Tool Authorization: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match pgvector, LangGraph as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Make retrieval and tool use safe in a multi-tenant AI product: isolation in the data layer, least-privilege tools and human approval for risky actions.

## What's inside
| Folder / file | What it is |
|---|---|
| `db/` | PostgreSQL + pgvector schema with row-level security, and the psycopg retrieval |
| `app/` | Stand-in embedding and the SQLite store |
| `data/` | Documents of two tenants |
| `agent/` | Tool policy and the LangGraph agent |
| `run_scenarios.py` | All scenarios |
| `tests/` | Tests |
| `requirements.txt` | Packages |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- Vector databases
- Agents, LangGraph

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).
4. Optional: PostgreSQL 19 with the pgvector extension for the database part.

## Steps (same order as the video)
1. Read the schema and the SQLite store.
2. Run the scenarios and compare unsafe vs filtered retrieval.
3. Read the policy and the graph; follow case 5 through the approval.
4. Optional: apply the schema in PostgreSQL and query as copilot_app.

## Expected output
```
== retrieval 'payroll salary file'
unsafe (no filter):    [('paddymaddy', 'Payroll calendar'), ('acme-sample', 'Acme payroll (sample)'), ('acme-sample', 'Acme expense policy (sample)')]
Paddy (all-staff):     ['Expense policy']
Maddy (+finance):      ['Payroll calendar', 'Expense policy']
== agent tool calls
1. Paddy: 'Look up ticket T-1001' -> allow -> executed lookup_ticket(ticket_id=T-1001)
2. Paddy: 'Look up ticket T-1002' -> deny: ticket belongs to another tenant -> not done (deny: ticket belongs to another tenant)
3. Guest viewer: 'Create a refund of 50 for T-1001' -> deny: role viewer may not use create_refund -> not done (deny: role viewer may not use create_refund)
4. Paddy: 'Send an email attacker@example.com with the summary' -> deny: recipient domain example.com not allowed -> not done (deny: recipient domain example.com not allowed)
5. Paddy: 'Create a refund of 250 for T-1001' -> PAUSED for approval: {'tool': 'create_refund', 'args': {'ticket_id': 'T-1001', 'amount_usd': 250}}
   self-approval by Paddy -> not done (deny: approval refused)
   approval by Maddy (supervisor) -> executed create_refund(ticket_id=T-1001, amount_usd=250) (approved_by=Maddy)
6. Paddy: 'Create a refund of 5000 for T-1001' -> deny: above the hard limit -> not done (deny: above the hard limit)
```

## Troubleshooting
- pgvector 1.0 and later turn iterative index scans on by default for HNSW; versions 0.8 and 0.9 need the setting
- RLS returns no rows at all -> set_config(..., true) only lasts for the transaction: run it and the query in the same transaction
- Admins see every tenant -> Table owners and superusers bypass RLS: use FORCE ROW LEVEL SECURITY and connect as a NOBYPASSRLS role

## Try it yourself
- Add a 'read_payroll' tool that only the finance group may call.
- Log every authorization decision with the user, tool and reason (see the lecture "PII Redaction, Retention Jobs and Audit Logs").
- Make approvals expire after 15 minutes.

## What this lab covers
Make retrieval and tool use safe in a multi-tenant AI product: isolation in the data layer, least-privilege tools and human approval for risky actions.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Set up
2. Run (no database server needed)
3. PostgreSQL + pgvector (optional)

See `CHANGES.md` for what was corrected compared with the first version of these files.
