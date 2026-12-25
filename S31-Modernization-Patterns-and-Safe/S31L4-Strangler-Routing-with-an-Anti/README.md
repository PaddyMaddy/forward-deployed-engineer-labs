# Strangler Routing with an Anti-Corruption Layer: Exercise Files

> These files were run end to end when this course was made (November 2026) with the versions listed under Prerequisites. Newer versions usually work; if a command or output looks different, check the tool's current documentation.

## What you'll practice
Move one capability out of a monolith without a big-bang switch: route by flag, translate at the boundary, keep a kill switch.

## What's inside
| Folder / file | What it is |
|---|---|
| `legacy_monolith.py` | The monolith stand-in |
| `invoice_service.py` | The new service |
| `acl.py` | Anti-corruption layer |
| `gateway.py` | Strangler gateway |
| `config/routes.json` | Routes and flags |
| `nginx/` | The same routing in nginx |
| `run_all.py` | Starts everything |
| `tests/` | Tests |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "Incremental Migration: Strangler Fig, ACL and Branch by Abstraction" (strangler fig, ACL, branch by abstraction)

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).

## Steps (same order as the video)
1. Start everything with `python run_all.py`.
2. Call the invoices API as paddy and as maddy.
3. Call the clean v2 API.
4. Change `percent` in routes.json (restart the gateway) and see more users move.
5. Run `pytest -q`.

## Expected output
```
monolith :8101  invoice-service :8102  gateway :8100
paddy -> x-served-by: invoices   {"SOURCE": "invoice-service", "COUNT": 2, ...}
maddy -> x-served-by: legacy     {"SOURCE": "monolith", "COUNT": 2, ...}
/v2: {"customer":{"id":"1000100","name":"PaddyMaddy Retail (sample)","status":"active"},"invoices":[{"number":"INV0091001",...,"net":"12500.00","tax":"2250.00","gross":"14750.00","due":"2026-11-15","status":"open"}, ...]}
pytest: 6 passed
```

## Troubleshooting
- Some users flip between old and new -> Route by a stable key (user id hash), never by random per request
- The new service leaks legacy field names -> Only acl.py may know them; review imports

## Try it yourself
- Your task from the video: add maddy to the allow-list in `routes.json`, restart and confirm she reaches the invoice service. Then add a route for `/api/customers` behind a new flag at 0 percent, write the same change in `strangler.conf` and test it with `nginx -t`.
- Add a route for /api/customers to a future customer service behind the same flag mechanism.
- Reload routes.json without restarting (watch the file).

## What this lab covers
Move one capability out of a monolith without a big-bang switch: route by flag, translate at the boundary, keep a kill switch.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Run
2. Try it (second terminal)
3. nginx instead of gateway.py (optional)
4. Tests

See `CHANGES.md` for what was corrected compared with the first version of these files.
