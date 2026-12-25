# Securing a FastAPI Service with OAuth2, JWT and API Keys: Exercise Files

> These files were run end to end when this course was made (November 2026) with the versions listed under Prerequisites. Newer versions usually work; if a command or output looks different, check the tool's current documentation.

## What you'll practice
Protect an API for people (OAuth2 + JWT with scopes) and for machines (API keys), including logout.

## What's inside
| Folder / file | What it is |
|---|---|
| `app/` | Package |
| `pyproject.toml` | Project, dependencies, pytest settings |
| `tests/` | Tests |
| `requirements.txt` | Packages |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lectures "A CRUD API with FastAPI: Methods, Status Codes, Versions, OpenAPI", "Dependency Injection, Middleware and Serving LLM Chains as APIs"

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).
4. Lab users: paddy / Paddy 2026 demo (all scopes), maddy / Maddy 2026 demo (read, write), viewer / Viewer 2026 demo (read). Sample accounts only.

## Steps (same order as the video)
1. Read security.py, then main.py.
2. Start the API with a random JWT_SECRET.
3. Log in as viewer and try read and write.
4. Use Authorize in /docs as maddy.
5. Log out and reuse the token.
6. Run the tests.

## Expected output
```
token claims: {"sub": "viewer", "scope": "tickets:read", "iss": "https://auth.paddymaddy.com", "aud": "ticket-api", "iat": 1796055226, "exp": 1796056126, "jti": "4fc1e823..."}
GET /v1/tickets              -> HTTP/1.1 200 OK
POST /v1/tickets             -> HTTP/1.1 403 Forbidden {"detail":"Missing scope: tickets:write"}
GET /v1/tickets (no token)   -> HTTP/1.1 401 Unauthorized, www-authenticate: Bearer
logout -> 204
GET /v1/me (same token)      -> {"detail":"Token revoked"}
```

## Troubleshooting
- Every token is invalid after a restart -> JWT_SECRET was not set, so a random one was made per process: set it in the environment
- 422 on /v1/auth/token -> The token endpoint takes form fields (username, password), not JSON

## Try it yourself
- Add refresh tokens (longer-lived, single use, rotated on every refresh).
- Switch to RS256 with a key pair so other services can verify tokens without the signing key.

## What this lab covers
Protect an API for people (OAuth2 + JWT with scopes) and for machines (API keys), including logout.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Run
2. Log in and call
3. Test
4. Corrections (use these instead)

See `CHANGES.md` for what was corrected compared with the first version of these files.
