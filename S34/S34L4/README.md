# API Contracts, Sequence Flows and Agent Boundaries: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match OpenAPI, diagrams as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Write the low-level design a developer can build from: API contracts, schema, sequences, agent boundaries and failure handling, kept consistent automatically.

## What's inside
| Folder / file | What it is |
|---|---|
| `ENGAGEMENT.md` | The sample client and project |
| `api/` | OpenAPI 3.2 contract |
| `db/` | Database schema |
| `diagrams/` | Sequence and state diagrams (Mermaid) |
| `config/` | Agent boundaries |
| `lld/` | The LLD document |
| `tools/` | check_lld.py |
| `test_lld.py` | Tests |
| `requirements.txt` | Packages |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "An HLD with NFRs, AI, Data, Security and Observability Layers" (the HLD)
- The lecture "Low-Level Design: Contracts, Schemas, Sequences and Failures" (LLD theory)

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux).
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).

## Steps (same order as the video)
1. Read the OpenAPI contract top to bottom.
2. Read the schema and the state diagram.
3. Read the three sequence diagrams.
4. Read the agent policy and the failure table.
5. Run `python tools/check_lld.py`, break one thing on purpose, run it again.
6. Run `pytest -q`.

## Expected output
```
$ python tools/check_lld.py
   OpenAPI 3.2.0 valid
   6 tables load in SQLite
   9 claim states agree
   8/8 operations appear in sequences
   2 agents read-only with limits
LLD checks: OK
$ pytest -q
4 passed
```

## Troubleshooting
- openapi-spec-validator says 3.2.0 is unsupported -> Upgrade: `pip install -U openapi-spec-validator` (0.9.0 or later supports OpenAPI 3.2)
- Mermaid preview shows a parse error -> Check for a colon in a participant alias or an unclosed Note; the files in diagrams/ parse with Mermaid 12.4

## Try it yourself
- Your task from the video: add an `on_hold` state for claims waiting on a missing coverage answer to the OpenAPI enum, the CHECK constraint and the state diagram (in the LLD and in `claim_states.mmd`), with transitions from extracting and back to received. Add a failure row for PolicyAdmin returning an unknown policy number, and run the check until it prints OK.
- Add a `GET /claims/{claimId}/audit` operation and make check_lld.py pass again (it must appear in a sequence).
- Add failure F11: OCR container out of memory on a 200-page scan.

## What this lab covers
Write the low-level design a developer can build from: API contracts, schema, sequences, agent boundaries and failure handling, kept consistent automatically.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Check the LLD
2. Run the tests

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- A step that needs an account, a paid resource, a live service or other people that are not part of the exercise files
- Failure-path diagram preview
- State diagram preview

See `CHANGES.md` for what was corrected compared with the first version of these files.
