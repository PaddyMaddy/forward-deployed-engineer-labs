# MongoDB Documents and Redis Caching: Exercise Files

> These files were run end to end when this course was made (November 2026) with the versions listed under Prerequisites. Newer versions usually work; if a command or output looks different, check the tool's current documentation.

## What you'll practice
Choose and use non-relational stores: documents for tickets, key-value for caching and fast state.

## What's inside
| Folder / file | What it is |
|---|---|
| `pyproject.toml` | pytest settings |
| `clients.py` | MongoDB / Redis clients (real or emulated) |
| `ticket_docs.py` | Tickets as documents |
| `cache.py` | Redis patterns |
| `demo.py` | The demo script |
| `mongosh_session.js` | The same steps in mongosh |
| `redis_commands.txt` | The same steps in redis-cli |
| `dynamodb_design.md` | The same data in DynamoDB (design) |
| `tests/` | Tests |
| `requirements.txt` | Packages |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "Joins, Aggregations, CTEs and Window Functions in PostgreSQL"
- Docker Desktop if you want real servers (optional)

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).
4. Optional: start MongoDB and Redis with Docker and set MONGO_URL / REDIS_URL; without them the demo uses in-memory emulators.

## Steps (same order as the video)
1. Read the document model and run the MongoDB part of the demo.
2. Repeat the steps in mongosh and check the plan uses an index (real server).
3. Read the DynamoDB design.
4. Run the Redis part and read cache.py.
5. Run the tests.

## Expected output
```
MongoDB: MongoDB at MONGO_URL
  inserted: 5
  indexes:  _id_, customer_recent, status_priority, tags
  open for customer 3: ['INC0010005', 'INC0010002']
  comments on INC0010002 after $push: 1
  open tickets by tag: [('vpn', 2), ('export', 1), ('hardware', 1), ('network', 1), ('payroll', 1), ('safety', 1)]
Redis: Redis at REDIS_URL
  first call    424.1 ms   hits=0 misses=1
  second call     0.2 ms   hits=1 misses=1
  TTL left: 60 s
  after invalidate, key exists: False
  rate limit (5 per minute): [True, True, True, True, True, False, False]
  session: {'user': 'maddy@paddymaddy.com', 'role': 'agent'}

(without MONGO_URL / REDIS_URL the same lines say "mongomock (in-memory emulator)" and "fakeredis (in-memory emulator)")
```

## Troubleshooting
- ServerSelectionTimeoutError -> MONGO_URL is set but no server answers: start the container or unset MONGO_URL
- Emulator and server differ -> mongomock and fakeredis cover common commands only; check anything important on a real server

## Try it yourself
- Add a TTL index that deletes resolved tickets 90 days after resolution.
- Replace the fixed-window limiter with a sliding window using a sorted set (ZADD, ZREMRANGEBYSCORE).

## What this lab covers
Choose and use non-relational stores: documents for tickets, key-value for caching and fast state.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Real servers (optional)
2. Run
3. Corrections (use these instead)

See `CHANGES.md` for what was corrected compared with the first version of these files.
