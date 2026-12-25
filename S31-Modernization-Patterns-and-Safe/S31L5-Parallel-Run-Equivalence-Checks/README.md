# Parallel Run, Equivalence Checks and Traffic Shifting: Exercise Files

> These files were run end to end when this course was made (November 2026) with the versions listed under Prerequisites. Newer versions usually work; if a command or output looks different, check the tool's current documentation.

## What you'll practice
Use real traffic to prove equivalence and let numbers, not feelings, decide when to shift users.

## What's inside
| Folder / file | What it is |
|---|---|
| `legacy_monolith.py` | Monolith stand-in |
| `acl.py` | Anti-corruption layer |
| `invoice_service.py` | New service (with the 1.0.0 bug switch) |
| `equivalence.py` | Normalize and compare |
| `parallel_run.py` | Shadow-traffic gateway |
| `ramp.py` | Traffic shifting policy |
| `replay.py` | Replays recorded traffic |
| `make_traffic.py` | Makes the traffic file |
| `data/` | 300 recorded requests (sample) |
| `tests/` | Test import path |
| `requirements.txt` | Packages |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "Strangler Routing with an Anti-Corruption Layer"

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).
4. Windows PowerShell: set the variable with `$env:HIDE_PAID=1` before `python replay.py` and `Remove-Item Env:HIDE_PAID` after.

## Steps (same order as the video)
1. Replay with the buggy release and read the differences.
2. Replay with the fixed release.
3. Read the ramp decisions.
4. Run `pytest -q`.

## Expected output
```
replayed 300 requests: compared 300, match 196, mismatch 104, new errors 0
  104 x $.COUNT: 2 != 1
  104 x $.ROWS: 2 items in legacy, 1 in new
ramp decision (now 5%): ROLLBACK: 0 errors, match 196/300
(fixed release)
replayed 300 requests: compared 300, match 300, mismatch 0, new errors 0
ramp decision (now 5%): ADVANCE to 25%: match 100.00% over 300, p95 ratio <about 1>
```

## Troubleshooting
- Everything mismatches -> A field that may differ (timestamps, ids, SOURCE) is not ignored in RULES
- Shadow calls slow users down -> Send the shadow request in the background with a short timeout; never let it fail the user's request

## Try it yourself
- Your task from the video: allow due dates with dashes (2026-11-15): normalize `DUE_DT` in `equivalence.py` and add a test. Then lower `min_samples` to 100 in `decide` and explain in one sentence why that is riskier.
- Add a tolerance rule for amounts that differ by less than 0.01.
- Write the ramp decision into the `config/routes.json` of the lecture "Strangler Routing with an Anti-Corruption Layer" with `ramp.apply()`.

## What this lab covers
Use real traffic to prove equivalence and let numbers, not feelings, decide when to shift users.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Replay
2. Live (three terminals)
3. Tests

See `CHANGES.md` for what was corrected compared with the first version of these files.
