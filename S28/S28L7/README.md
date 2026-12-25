# An AI App Calling Enterprise APIs in an ERP Workflow: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match SAP, Salesforce and ServiceNow (local mocks) and a legacy SOAP system as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Build an AI-assisted workflow across four enterprise systems with the safety habits real projects need: coded policy, dry run, idempotent writes, audit trail.

## What's inside
| Folder / file | What it is |
|---|---|
| `credit_review_agent.py` | The workflow app |
| `mocks/` | SAP, Salesforce and ServiceNow stand-ins |
| `legacy/` | The legacy SOAP AR service |
| `clients/` | API clients |
| `mapping/` | Legacy data mapping |
| `start_lab.sh / start_lab.ps1` | Start everything |
| `tests/` | Tests |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lectures "SAP, Salesforce and ServiceNow APIs: Catalogs, OData, Webhooks", "An MCP Server in Front of an Enterprise System", "Calling a SOAP Service and Mapping Legacy Data for AI"

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).

## Steps (same order as the video)
1. Start the four systems.
2. Run the workflow as a dry run and read the plan.
3. Run it with `--apply`, then again to see idempotency.
4. Read the audit file.
5. Run `pytest -q`.

## Expected output
```
4000002  Acme Retail (sample)         hold                230%  DRY RUN: nothing written
   note: Order 4000002 for Acme Retail (sample) (48200.00 USD) is blocked by the SAP credit check. Decision: hold. Reasons: disputed invoice overdue 61 days; legacy AR status is 'on credit hold'; projected exposure 230% of limit. Account owner Maddy is informed through a Salesforce case.
4000004  PaddyMaddy Retail (sample)   recommend-release    86%  DRY RUN: nothing written
   note: Order 4000004 for PaddyMaddy Retail (sample) (12000.00 USD) is blocked by the SAP credit check. Decision: recommend-release. Reasons: projected exposure 86% of limit; oldest overdue invoice 15 days (policy max 60). Account owner Paddy is informed through a Salesforce case.
audit: 4 lines -> out/audit-2026-11-30.jsonl

(with --apply)  ... created INC0010106 and Case 500PM...   /  created INC0010107 and Case 500PM...
(again)         ... skipped: INC0010106 already exists for SO-4000002
```

## Troubleshooting
- Connection refused on 8085 -> Start the SOAP service (start_lab) before the workflow
- Duplicate incidents in a real instance -> Keep the correlation_id lookup before every create

## Try it yourself
- Add a rule: orders above 100,000 always need a second approver.
- Expose review() as an MCP tool (see the lecture "An MCP Server in Front of an Enterprise System") with a confirm step.

## What this lab covers
Build an AI-assisted workflow across four enterprise systems with the safety habits real projects need: coded policy, dry run, idempotent writes, audit trail.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Start the four systems
2. Run the workflow (second terminal)
3. Tests

See `CHANGES.md` for what was corrected compared with the first version of these files.
