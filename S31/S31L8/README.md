# Strangle One Capability Out of a Monolith with a Parallel Run: Exercise Files

> These files were run end to end when this course was made (November 2026) with the versions listed under Prerequisites. Newer versions usually work; if a command or output looks different, check the tool's current documentation.

## What you'll practice
Carry one capability from the monolith to a new service with no big bang and a tested way back.

## What's inside
| Folder / file | What it is |
|---|---|
| `lab/` | Package marker |
| `equivalence.py` | Normalize and compare (see the lecture "Parallel Run, Equivalence Checks and Traffic Shifting") |
| `ramp.py` | Ramp policy (see the lecture "Parallel Run, Equivalence Checks and Traffic Shifting") |
| `walkthrough.py` | The six phases |
| `tests/` | Test import path |
| `requirements.txt` | Packages |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lectures "Golden-Master Tests and Seams on Legacy Code", "Strangler Routing with an Anti-Corruption Layer", "Parallel Run, Equivalence Checks and Traffic Shifting", "Schema Conversion, CDC with Debezium, Validation and Cutover"

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).

## Steps (same order as the video)
1. Run `python walkthrough.py` and read each phase.
2. Change the new service on purpose (e.g. status mapping) and watch phase 2 and 3 fail.
3. Run `pytest -q`.

## Expected output
```
1. golden master of the monolith's invoice reads: 4 invoices, 2 customers
2. initial load: 4 invoices copied; new service vs golden master: 0 differences
3. shadow reads: 240 compared, 240 match -> ramp: ADVANCE to 5%: match 100.00% over 240, p95 ratio 1.00
4. pay INV0091001 through the gateway (writes -> legacy): before relay 1 differences; relay sent 1; after: 0 differences
5. CUTOVER: writes -> new service (new); reverse relay sent 1; monolith copy matches: True
6. ROLLBACK drill: writes -> legacy (legacy), forward relay sent 2; reads still 300/300 matching
```

## Troubleshooting
- Phase 2 shows differences -> The new service's mapping differs from the monolith's: fix to_legacy/from_legacy
- Relay sends the same change twice after a crash -> That is expected (at least once): /internal/apply must be an idempotent upsert

## Try it yourself
- Your task from the video: add a second write, cancel invoice, on both sides with outbox rows, add it to the gateway's write switch, and add a walkthrough phase that checks the reverse relay after cutover. Then write a half-page runbook with go and no-go checks.
- Run the relay in a loop every second and pay invoices from two terminals.
- Replace the relay with the Debezium setup from the lecture "Schema Conversion, CDC with Debezium, Validation and Cutover".

## What this lab covers
Carry one capability from the monolith to a new service with no big bang and a tested way back.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Run

See `CHANGES.md` for what was corrected compared with the first version of these files.
