# A Webhook Consumer That Never Double-Processes: Exercise Files

> These files were run end to end when this course was made (November 2026) with the versions listed under Prerequisites. Newer versions usually work; if a command or output looks different, check the tool's current documentation.

## What you'll practice
Prove, not just claim, that a webhook consumer processes every event once: parallel duplicates, racing workers, a crash at the worst moment and a downstream outage.

## What's inside
| Folder / file | What it is |
|---|---|
| `ACCEPTANCE.md` | What your consumer must prove (start here) |
| `app/` | Consumer API, durable inbox, worker, idempotent ServiceNow note, SQS transport |
| `fire_duplicates.py` | Sends the same event many times in parallel |
| `mock_servicenow.py` | Local mock of the ServiceNow Table API |
| `postman/` | Collection that signs requests and sends duplicates |
| `tests/` | 8 tests (servers on ports 9312 and 9313) |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lectures "A Webhook Receiver with Idempotency Keys, Backoff and a DLQ" and "Pagination, Rate Limits, Contract Tests and Credential Rotation"
- Optional: your own ServiceNow PDI instead of the mock (PDIs can be reclaimed when inactive)

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).
4. Create a webhook secret and set WEBHOOK_SECRET; set SN_PASSWORD=change-me-locally for the mock (see COMMANDS.md).
5. For Postman: put the same secret into the environment variable `webhook_secret`.

## Steps (same order as the video)
1. Read ACCEPTANCE.md, then app/inbox.py, app/effects.py and app/worker.py.
2. Start the mock ServiceNow and the consumer.
3. Fire 20 and 5 parallel duplicates.
4. Run a worker that crashes after the side effect; check the stats.
5. Wait for the lease to expire and run a second worker.
6. Check the work notes on the incident.
7. Run the Postman collection.
8. Run `pytest -q`.

## Expected output
```
msg_vpn_0001: {'duplicate': 19, 'accepted': 1}
msg_battery_0002: {'duplicate': 4, 'accepted': 1}
[worker-1] crashed after the side effect of msg_vpn_0001 (practice)
{"pending":1,"processing":1,"done":0,"dead":0,"deliveries":25}
[worker-2] msg_vpn_0001 done: note already on INC0010002 (skipped)
[worker-2] msg_battery_0002 done: note added to INC0010004
[worker-2] nothing ready: {'pending': 0, 'processing': 0, 'done': 2, 'dead': 0, 'deliveries': 25}
{"result":[{"number":"INC0010002","work_notes":"[2026-11-30 14:38:58] PaddyMaddy automation: incident.created received, triage started [evt:msg_vpn_0001]"}]}

newman: requests 4, assertions 4, failed 0
pytest -q: 8 passed
```

## Troubleshooting
- database is locked -> Keep one connection per call and BEGIN IMMEDIATE for claims (as in inbox.py); on several hosts move to PostgreSQL
- worker-2 says nothing ready right after the crash -> The 30 s lease of the crashed worker has not expired yet; wait and run again
- Postman: 401 no matching signature -> The environment's webhook_secret must equal the consumer's WEBHOOK_SECRET
- Postman: Identifier 'CryptoJS' has already been declared -> Name the required library differently (`const cryptojs = require('crypto-js')`), as in the collection

## Try it yourself
- Point SN_BASE_URL at your own PDI and repeat the crash test.
- Add an outbox table so the consumer can also emit events exactly once.
- Port inbox.py to PostgreSQL with FOR UPDATE SKIP LOCKED and run three workers.

## What this lab covers
Prove, not just claim, that a webhook consumer processes every event once: parallel duplicates, racing workers, a crash at the worst moment and a downstream outage.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Setup
2. Terminal 1: mock ServiceNow
3. Terminal 2: consumer
4. Terminal 3: attack and process
5. Postman collection (needs Node.js)
6. Tests
7. Corrections (use these instead)

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- Postman desktop Collection Runner needs a signed-in Postman account, none is registered for this course

See `CHANGES.md` for what was corrected compared with the first version of these files.
