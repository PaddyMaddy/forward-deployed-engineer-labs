# Background Jobs, Streaming Responses and API Integration Tests: Exercise Files

> These files were run end to end when this course was made (November 2026) with the versions listed under Prerequisites. Newer versions usually work; if a command or output looks different, check the tool's current documentation.

## What you'll practice
Keep requests fast by moving slow work to workers, show progress live, stream big responses, and test the whole system for real.

## What's inside
| Folder / file | What it is |
|---|---|
| `app/` | Package |
| `pyproject.toml` | Project, dependencies, pytest settings |
| `tests/` | Tests |
| `worker.py` | Background job worker |
| `requirements.txt` | Packages |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "Rate Limiting, Timeouts, Idempotency and Redis Caching"

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).
4. For the manual run you need a Redis (Docker: `docker run -d -p 6379:6379 redis:8`). The tests start their own Redis-protocol server.

## Steps (same order as the video)
1. Read the API and the worker.
2. Start Redis, the API and a worker.
3. Request a report and follow its events.
4. Download the CSV and try the streamed export.
5. Read the test harness and run the tests.

## Expected output
```
HTTP/1.1 202 Accepted
location: /v1/jobs/fb81654f074b
{"job_id":"fb81654f074b","status":"queued"}
event: progress
data: {"status": "running", "progress": 25}
...
event: progress
data: {"status": "done", "progress": 100}
event: end
data: {"status": "done"}
ticket_id,category,priority,status
1002,hardware,P3,open
worker: job fb81654f074b: done

$ pytest -q
.....                                                                    [100%]
5 passed in 2.02s
```

## Troubleshooting
- Job stays 'queued' -> No worker is running, or it points at another Redis (check REDIS_URL in both terminals)
- Integration tests hang at start -> Something else uses the chosen port: set TEST_PORTS=9300-9399 (or any free range)

## Try it yourself
- Run two workers and watch BRPOP share the jobs.
- Cancel a job: add DELETE /v1/jobs/{id} that the worker checks between steps.

## What this lab covers
Keep requests fast by moving slow work to workers, show progress live, stream big responses, and test the whole system for real.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Run (needs a Redis)
2. Try it
3. Integration tests (no Redis needed)
4. Corrections (use these instead)

See `CHANGES.md` for what was corrected compared with the first version of these files.
