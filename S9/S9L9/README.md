# A Secure FastAPI Backend for an AI Application: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match FastAPI, Postman, Pydantic, Redis, Swagger UI, curl, pytest as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Assemble a production-shaped AI backend where security, cost control and reliability are built in, not added later.

## What's inside
| Folder / file | What it is |
|---|---|
| `.env.example` | Environment variables (placeholders) |
| `Dockerfile` | Container image definition |
| `app/` | Package |
| `postman/` | Postman collection (v2.1) |
| `pyproject.toml` | Project, dependencies, pytest settings |
| `tests/` | Tests |
| `requirements.txt` | Packages |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lectures "A CRUD API with FastAPI: Methods, Status Codes, Versions, OpenAPI", "Dependency Injection, Middleware and Serving LLM Chains as APIs", "Securing a FastAPI Service with OAuth2, JWT and API Keys", "Rate Limiting, Timeouts, Idempotency and Redis Caching", "Background Jobs, Streaming Responses and API Integration Tests"

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).
4. Copy .env.example to .env and fill JWT_SECRET (and REDIS_URL / provider keys if you use them). Never commit .env.
5. Lab users: maddy / Maddy 2026 demo (assist), paddy / Paddy 2026 demo (assist + admin), viewer / Viewer 2026 demo (no scopes). Sample accounts only.

## Steps (same order as the video)
1. Read the modules in the order of a request.
2. Run the API, log in and call /v1/assist with and without repeating the key.
3. Try the stream and an injection attempt.
4. Read the audit log as admin.
5. Run the Postman collection and the tests.
6. Build the container (optional).

## Expected output
```
POST /v1/assist (key k-0001-demo)  -> 200, ratelimit-remaining: 9, "cached": false
POST /v1/assist (same key)         -> 200, idempotent-replayed: true
POST /v1/assist (new key)          -> 200, "cached": true
{"summary":"VPN drops every 10 minutes. Austin office, since the client update. Category: network. Priority: P2.","cached":true}
injection attempt                  -> {"detail":"Request refused by the input guard"}
stream: Laptop| battery| swelling.| Category:| hardware.| Priority:| P1.  then {"valid": true}
GET /v1/admin/audit?n=3 (paddy)    -> [{"user":"maddy","action":"assist_stream",...},{"user":"maddy","action":"assist",...},...]
```

## Troubleshooting
- 401 after restarting the server -> Tokens are signed with JWT_SECRET: keep it the same between restarts
- 502 'failed the output check' -> A real model answered in another format: tighten the prompt or the parser; never pass unchecked model text to other systems

## Try it yourself
- Add `POST /v1/assist/classify`, which returns only the category and the priority as JSON fields. Reuse the same token, rate limit, idempotency, input guard and audit, and reject any category outside the allowed list. Write two tests, one for a normal ticket and one for an injection attempt, and add the request to the Postman collection.
- Add a per-user daily token budget stored in Redis.
- Log prompt and answer hashes (not texts) in the audit for privacy.

## What this lab covers
Assemble a production-shaped AI backend where security, cost control and reliability are built in, not added later.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Run
2. Use it
3. Container
4. Test
5. Corrections (use these instead)

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- Real step not possible here: saving and running a Postman collection needs a signed-in Postman account, and none is registered for this course
- Real step not possible here: Docker build needs Docker and a base image download

See `CHANGES.md` for what was corrected compared with the first version of these files.
