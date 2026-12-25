# Human Approval, Audit Trail and Simulating Read-Only Write Paths: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match LangGraph and the read-only SAP sandbox as they looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Make an acting agent safe enough for production: approval before every write, an audit trail nobody can quietly edit, and honest simulation where a system cannot be written to.

## What's inside
| Folder / file | What it is |
|---|---|
| `starter/` | The project at the start of this lecture (= final of the previous lecture). Work in this folder. |
| `final/` | The project at the end of this lecture, with its tests |
| `COMMANDS.md` | Every command shown in the video, in order |
| `model-answer/` | One way to solve the task at the end of the video |

## Prerequisites
- The lecture "A LangGraph Agent That Answers and Acts Across Systems"

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).

## Steps (same order as the video)
1. Read the write node, audit.py and the SAP unblock tool.
2. Approve one write and reject another with approve_cli.
3. Run the SAP unblock and read the simulated-writes file.
4. Verify the audit trail; edit one line and verify again.
5. Run `pytest -q`.

## Expected output
```
APPROVAL NEEDED: create_incident
...
-> approved by Maddy
...
SAP order 5001 ... open incidents: none; customer 1000123 is Acme Retail (sample); done: create_incident -> INC0010106.

OK: 8 entries, chain intact
```

## Troubleshooting
- The write was not executed after approval -> The service account still needs ALLOW_WRITES=true: approval and permission are separate
- TAMPERED: chain broken -> Someone edited out/audit.jsonl; restore it from the WORM copy

## Try it yourself
- Store the checkpoints in SQLite so an approval can come hours later.
- Require two approvers for priority 1 incidents.

## What this lab covers
Make an acting agent safe enough for production: approval before every write, an audit trail nobody can quietly edit, and honest simulation where a system cannot be written to.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Approve in the terminal
2. Audit
3. Live mode against the read-only sandbox
4. Tests

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- Resource we do not have: a Slack workspace with an approval app wired to the agent service

See `CHANGES.md` for what was corrected compared with the first version of these files.
