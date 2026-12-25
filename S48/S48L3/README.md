# Exception Handling, Audit and Before-vs-After Measurement: Exercise Files

> These files were run end to end when this course was made (November 2026) with the versions listed under Prerequisites. Newer versions usually work; if a command or output looks different, check the tool's current documentation.

## What you'll practice
Run an AI automation like a production system: exception queues with owners and SLAs, safe retries, dead letters, a tamper-evident audit trail and an honest before-vs-after measurement.

## What's inside
| Folder / file | What it is |
|---|---|
| `starter/` | The project from the lecture "A Human Verification Screen and the SAP Lookup and Simulated Posting". Work here. |
| `final/app/exceptions.py` | Routing, retries, dead letters |
| `final/app/audit.py` | Hash-chained audit trail |
| `final/measure/` | Pilot batch and before-vs-after report |
| `final/data/baseline_manual.csv` | Manual baseline (sample) |
| `final/config/measure.json` | Estimate assumptions |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "A Human Verification Screen and the SAP Lookup and Simulated Posting" (starts from its final/)
- Operations, audit and compliance

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).
4. Run `python scripts/make_samples.py`.

## Steps (same order as the video)
1. Read the routing table and the retry rule.
2. Read the audit trail code.
3. Simulate a short and a long SAP outage.
4. Verify and tamper with the audit trail.
5. Run the pilot and the before-vs-after report.
6. Run the tests.

## Expected output
```
| Touchless rate | 0% | 70% | measured |
| Effort per invoice (min) | 17.5 | 0.8 | baseline measured / pilot estimated |
Exceptions by queue: {"ap-data": 5, "non-po": 3, "buyer": 2, "duplicates": 2}
Audit trail: 104 records, chain verified.
$ pytest -q
21 passed
```

## Troubleshooting
- before_after.py says the audit file is empty -> Run `python measure/run_pilot.py` first
- 'audit trail broken at record N' -> The file was edited or truncated: restore it from the WORM copy; never repair it in place

## Try it yourself
- Add an SLA breach report: open items past sla_due by queue.
- Add a weekly job that copies audit.jsonl to object storage with retention lock.

## What this lab covers
Run an AI automation like a production system: exception queues with owners and SLAs, safe retries, dead letters, a tamper-evident audit trail and an honest before-vs-after measurement.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Setup
2. Run (optional: the API against the stand-in over HTTP)
3. Outages, dead letter and audit (one Python session)
4. Pilot and report
5. Tests

See `CHANGES.md` for what was corrected compared with the first version of these files.
