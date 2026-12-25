# Rate Limiting, Timeouts, Idempotency and Redis Caching: Exercise Files

> These files were run end to end when this course was made (November 2026) with the versions listed under Prerequisites. Newer versions usually work; if a command or output looks different, check the tool's current documentation.

## What you'll practice
Protect an API and its dependencies: limits, safe retries, timeouts and caching.

## What's inside
| Folder / file | What it is |
|---|---|
| `app/` | Package |
| `pyproject.toml` | Project, dependencies, pytest settings |
| `tests/` | Tests |
| `requirements.txt` | Packages |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "Securing a FastAPI Service with OAuth2, JWT and API Keys"
- The lecture "MongoDB Documents and Redis Caching" (Redis patterns)

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).
4. Optional: a real Redis (REDIS_URL=redis://localhost:6379/0); without it fakeredis keeps the state in memory.

## Steps (same order as the video)
1. Read the four modules.
2. Start the KB stand-in and the API.
3. Repeat a POST with the same Idempotency-Key.
4. Search twice; then break the KB service and search again.
5. Hit the rate limit.
6. Run the tests.

## Expected output
```
POST /v1/tickets (Idempotency-Key: 7d0c-4f1e-retry)  -> 201 Created, ratelimit-remaining: 4
POST again, same key                                  -> 201 Created, idempotent-replayed: true (same id 1001)
GET /v1/kb/search?q=vpn                               -> 200, x-cache: MISS ; again -> x-cache: HIT
after 2 failures (retried): 200 in 0.487117s
{"detail":"Knowledge base did not answer in time"}  (504 in 2.003330s)
201 201 201 429 429
HTTP/1.1 429 Too Many Requests
retry-after: 58
```

## Troubleshooting
- Every instance has its own limits -> Point all instances at the same Redis (REDIS_URL); in-memory fakeredis is per process
- Retries make an outage worse -> Retry only idempotent calls, cap attempts, add jitter and an overall deadline

## Try it yourself
- Add a circuit breaker: after 5 failures skip the KB for 30 s and return 503 at once.
- Serve the last cached answer when the KB is down (stale-if-error).

## What this lab covers
Protect an API and its dependencies: limits, safe retries, timeouts and caching.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Run both services
2. Try it
3. Test

See `CHANGES.md` for what was corrected compared with the first version of these files.
