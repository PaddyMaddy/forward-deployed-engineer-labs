# A Webhook Receiver with Idempotency Keys, Backoff and a DLQ: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match FastAPI, Redis/SQS, Python as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Receive webhooks safely: verify who sent them, accept each one once, answer fast, and retry failures with backoff until they succeed or land in a dead-letter queue you can inspect and replay.

## What's inside
| Folder / file | What it is |
|---|---|
| `app/` | The receiver (main.py), signatures, the Redis queue, the worker, the SQS variant |
| `send_event.py` | Sends signed test webhooks, including duplicates |
| `sqs_demo.py` | Shows the SQS redrive policy moving a poison message to the DLQ |
| `data/` | Sample incident events |
| `tests/` | 15 tests |
| `requirements.txt` | Packages |
| `.env.example` | Settings to copy into `.env` |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lectures "A Typed, Packaged Python Project with uv, mypy and Logging" (FastAPI basics), "pytest Fixtures, Mocking and API Regression Tests" (pytest)
- Optional: Docker Desktop for a real Redis server; an AWS account for the real SQS run

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).
4. Create a webhook secret (see COMMANDS.md) and set WEBHOOK_SECRET in your terminal.

## Steps (same order as the video)
1. Read `app/signing.py`, `app/main.py`, `app/queue.py` and `app/worker.py`.
2. Start the receiver in practice mode (`REDIS_URL=memory:// INLINE_WORKER=1`).
3. Send one event, then the same event three times.
4. Send a request with a fake signature.
5. Send a flaky event and an always-failing event; watch the worker log.
6. Check `/admin/stats` and `/admin/dlq`, then replay the dead event.
7. Run `python sqs_demo.py`.
8. Run `pytest -q`.

## Expected output
```
$ python send_event.py --number INC0010102 --times 3
202 {"status":"queued","id":"msg_0499e42a6ee74ee0847097b4"}
200 {"status":"duplicate","id":"msg_0499e42a6ee74ee0847097b4"}
200 {"status":"duplicate","id":"msg_0499e42a6ee74ee0847097b4"}

worker log:
[worker] msg_5fd7fee474be46fc90af42bc attempt 1 failed: downstream ticketing API returned 503 -> retry 1 in 0.7s
[worker] msg_5fd7fee474be46fc90af42bc attempt 2 failed: downstream ticketing API returned 503 -> retry 2 in 2.0s
[worker] msg_5fd7fee474be46fc90af42bc attempt 3: stored INC0010103
[worker] msg_down_demo attempt 5 failed: downstream ticketing API timed out -> moved to DLQ (max attempts)

$ curl -s http://127.0.0.1:8000/admin/stats
{"ready":0,"processing":0,"retry":0,"dlq":1,"processed":3}

$ python sqs_demo.py
queue: paddymaddy-webhooks | dlq: paddymaddy-webhooks-dlq | maxReceiveCount=3
good message -> {'ok': 1, 'failed': 0}
receive 1: poison message -> {'ok': 0, 'failed': 1}
receive 2: poison message -> {'ok': 0, 'failed': 1}
receive 3: poison message -> {'ok': 0, 'failed': 1}
receive 4: poison message -> {'ok': 0, 'failed': 0}
in DLQ: ['msg_poison']

$ pytest -q
15 passed
```

## Troubleshooting
- 401 'timestamp outside the 5 minute tolerance' -> Your PC clock is off, or you re-sent an old request; send a fresh one
- 401 'no matching signature' for your own requests -> The receiver and send_event.py must use the same WEBHOOK_SECRET; and never re-serialise the JSON before verifying (verify the raw bytes)
- redis.exceptions.ConnectionError -> No Redis server: start the Docker container, or use REDIS_URL=memory:// with INLINE_WORKER=1
- Retry waits differ from the video -> Full jitter picks a random wait each time; only the upper bound (1, 2, 4, 8 s ...) is fixed

## Try it yourself
- Return 429 with Retry-After when the ready list is longer than 1,000 jobs (load shedding).
- Add a `/admin/dlq/replay-all` endpoint with a dry-run flag.
- Switch sqs_backend to a FIFO queue with MessageDeduplicationId = webhook-id and note what the 5 minute window does and does not protect.

## What this lab covers
Receive webhooks safely: verify who sent them, accept each one once, answer fast, and retry failures with backoff until they succeed or land in a dead-letter queue you can inspect and replay.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Setup
2. Redis (optional, needs Docker)
3. Run the receiver (terminal 1)
4. Send events (terminal 2)
5. SQS
6. Tests
7. Corrections (use these instead)

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- A step that needs an account, a paid resource, a live service or other people that are not part of the exercise files

See `CHANGES.md` for what was corrected compared with the first version of these files.
