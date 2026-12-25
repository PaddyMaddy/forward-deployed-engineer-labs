# PII Redaction, Retention Jobs and Audit Logs: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match PostgreSQL, logging as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Build the data-protection controls an enterprise customer will ask about: redaction, pseudonymization, retention with legal hold, erasure requests and tamper-evident audit logs.

## What's inside
| Folder / file | What it is |
|---|---|
| `app/` | Redaction, logging filter, store with retention and audit |
| `config/` | Retention schedule |
| `db/` | The PostgreSQL version |
| `demo.py` | End-to-end walk-through |
| `tests/` | Tests |
| `requirements.txt` | Packages |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "Data Protection in AI Systems: PII, Retention and Audit" (data protection theory)
- The lecture "PII Guardrails, an AI Threat Model and a Red-Team Run" (PII detection with Presidio)
- Only for the optional PostgreSQL part: a PostgreSQL server with the pg_cron extension, with `shared_preload_libraries = 'pg_cron'` and `cron.database_name = 'copilot'` in postgresql.conf

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).

## Steps (same order as the video)
1. Read the redaction rules and the logging filter.
2. Read the store and the retention schedule.
3. Run the demo and follow each control.
4. Read the PostgreSQL version.

## Expected output
```
== stored rows (redacted, pseudonymized)
   (1, 'u_30dad962ae2bf975', 'chat', '', 'VPN drops, call me on [PHONE]')
   (2, 'u_a3ec512e030f1229', 'chat', '', 'My password is [PASSWORD] please reset it')
   (3, 'u_30dad962ae2bf975', 'chat', '', 'Mailbox full')
   (4, 'u_73a8fb85d059f2ea', 'ticket_link', '', 'Payroll export failed for acme (sample)')
   (5, 'u_a3ec512e030f1229', 'chat', 'legal_hold', 'Laptop spill, card [CARD] on file?')
   (6, 'u_30dad962ae2bf975', 'chat', '', 'Teams offline')
== log file (PII filtered before writing)
   stored conversation 2 for [EMAIL]: My password is [PASSWORD] please reset it
== retention dry run: {'chat': [1, 2], 'ticket_link': []}
== retention purge:   {'chat': [1, 2], 'ticket_link': []}
== erasure request for lead-engineer@example.com: deleted 2
== remaining rows: [4, 5]
== audit chain valid: (True, None)
== update through the app connection refused: audit_log is append-only
== after tampering with the file, audit chain valid: (False, 8)
```

## Troubleshooting
- database is locked -> Close the application connection before opening the file with another connection
- A pattern redacts too much (order numbers as phones) -> Tighten the pattern and add a test case for the false positive

## Try it yourself
- Add a retention class 'feedback' with 90 days.
- Write the audit chain head hash to a second system every night.
- Add Presidio (see the lecture "PII Guardrails, an AI Threat Model and a Red-Team Run") to catch names.

## What this lab covers
Build the data-protection controls an enterprise customer will ask about: redaction, pseudonymization, retention with legal hold, erasure requests and tamper-evident audit logs.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Set up
2. Run
3. PostgreSQL (optional, needs pg_cron)

See `CHANGES.md` for what was corrected compared with the first version of these files.
