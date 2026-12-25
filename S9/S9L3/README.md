# A CRUD API with FastAPI: Methods, Status Codes, Versions, OpenAPI: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match FastAPI, curl, Postman; FastAPI, Pydantic, Swagger UI as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Design and build a REST API that uses HTTP correctly and documents itself.

## What's inside
| Folder / file | What it is |
|---|---|
| `app/` | Package |
| `openapi.json` | OpenAPI 3.1 document exported from the running API |
| `postman/` | Postman collection (v2.1) |
| `pyproject.toml` | Project, dependencies, pytest settings |
| `tests/` | Tests |
| `requirements.txt` | Packages |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "A Typed, Packaged Python Project with uv, mypy and Logging" (classes)
- The lectures "HTTP and REST Fundamentals: Methods, Status Codes and Contracts", "FastAPI Engineering: Routing, Models, Dependencies and Middleware" (theory)

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).

## Steps (same order as the video)
1. Read the models, then the routes.
2. Start the API and make the curl calls in order.
3. Open /docs and try a request.
4. Import the Postman collection. In its variables, set `adminPassword` to the lab password `change me now`, then run it.
5. Run the tests.

## Expected output
```
$ curl -i -X POST http://127.0.0.1:8000/v1/tickets -H 'Content-Type: application/json' -d '{"title":"VPN drops every 10 minutes","requester":"lead-engineer@example.com","priority":"P2"}'
HTTP/1.1 201 Created
location: /v1/tickets/1001
{"id":1001,"title":"VPN drops every 10 minutes","requester":"lead-engineer@example.com","priority":"P2","status":"open","description":null,"created_at":"...","updated_at":"..."}

$ curl -i http://127.0.0.1:8000/v1/tickets/9999
HTTP/1.1 404 Not Found
content-type: application/problem+json
{"type":"about:blank","title":"Ticket not found","status":404,"detail":null}

$ curl -X POST .../v1/tickets -d '{"title":"VPN","requester":"paddy"}'   (422)
{"detail":[{"type":"string_too_short","loc":["body","title"],"msg":"String should have at least 5 characters",...},{"type":"value_error","loc":["body","requester"],"msg":"value is not a valid email address: An email address must have an @-sign.",...}]}

DELETE -> 204
$ curl -u paddy:'change me now' .../v1/admin/stats
{"tickets":0,"asked_by":"paddy"}
```

## Troubleshooting
- 422 with 'Extra inputs are not permitted' -> The models forbid unknown fields on purpose: check the field names
- Admin call always 401 -> Default lab credentials are paddy / change me now; set ADMIN_USER and ADMIN_PASSWORD to change them

## Try it yourself
- Add ETag + If-Match to PUT so two editors cannot overwrite each other (412 Precondition Failed).
- Add a Deprecation header to every v1 response.

## What this lab covers
Design and build a REST API that uses HTTP correctly and documents itself.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Run
2. Try it with curl
3. Test

See `CHANGES.md` for what was corrected compared with the first version of these files.
