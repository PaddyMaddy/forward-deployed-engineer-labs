# The Platform Stack and RAG over Docs with Workflow Triggers: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match Next.js, FastAPI, PostgreSQL, Redis as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Build the backbone of an AI customer-support product: a chat API with grounded answers and event-driven workflows on Redis Streams.

## What's inside
| Folder / file | What it is |
|---|---|
| `starter/` | Help-center articles. Work here. |
| `final/backend/` | API, worker, tests, Dockerfile |
| `final/web/` | Next.js chat widget (run npm install) |
| `final/docker-compose.yml` | The local stack |
| `final/data/help/` | Help-center articles (sample) |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- FastAPI, databases, RAG
- Docker Desktop for the full stack

## Setup
1. Docker Desktop for `docker compose up`, or Python 3.13 + uv for the backend alone (`REDIS_URL=fakeredis://`).

## Steps (same order as the video)
1. Read the compose file and start the stack.
2. Build the models, the help-center RAG and the intents.
3. Build the workflow publisher and worker.
4. Build the API and try a question and a refund.
5. Run the tests.

## Expected output
```
{"text": "Refunds go back to the original payment method within 5 to 7 business days after we receive the item. [1]", "found": true, "citations": [{"n": 1, "doc": "returns-refunds", "title": "Returns and refunds > Refund timing"}]}
$ pytest -q
5 passed
```

## Troubleshooting
- redis.exceptions.ConnectionError -> Start Redis (docker compose) or use REDIS_URL=fakeredis:// for a quick try
- Worker sees nothing -> Events are read with '>' only once per group; use XPENDING / XAUTOCLAIM to re-drive unacknowledged ones

## Try it yourself
- Add an 'order status' workflow.
- Run two workers with different WORKER_NAME and watch the group share the events.

## What this lab covers
Build the backbone of an AI customer-support product: a chat API with grounded answers and event-driven workflows on Redis Streams.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Full stack (Docker)
2. Without Docker
3. Worker (with real Redis)
4. Tests

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- A step that needs an account, a paid resource, a live service or other people that are not part of the exercise files
- Chat widget in the browser on localhost:3000: needs the full container stack
- Widget answer with marker and source

See `CHANGES.md` for what was corrected compared with the first version of these files.
