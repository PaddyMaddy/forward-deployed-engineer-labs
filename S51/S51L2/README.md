# Strangling the Legacy Claims-Status Capability: Exercise Files

> These files were run end to end when this course was made (November 2026) with the versions listed under Prerequisites. Newer versions usually work; if a command or output looks different, check the tool's current documentation.

## What you'll practice
Replace a legacy capability safely with the strangler fig pattern: facade, shadow traffic, a parity gate and a canary.

## What's inside
| Folder / file | What it is |
|---|---|
| `starter/` | The project from the lecture "Capstone Discovery and the Design Pack: BRD, TDD, AI Spec, SOW, ADRs". Work here. |
| `final/legacy/` | CLM-1998 stand-in |
| `final/new_service/` | New service and migration |
| `final/facade/` | Facade and parity report |
| `final/scripts/replay_traffic.py` | Traffic replay |

## Prerequisites
- The lecture "Capstone Discovery and the Design Pack: BRD, TDD, AI Spec, SOW, ADRs" (starts from its final/)

## Setup
1. Open a terminal in `final/` (or `starter/` to build it yourself).
2. `uv venv`, activate it, then `uv pip install -r requirements.txt`.

## Steps (same order as the video)
1. Read the legacy format.
2. Build the new service and the facade.
3. Start with the first, wrong mapping: copy `config/status_codes_first_mapping.json` over `config/status_codes.json`. Replay in shadow mode and read the parity report (72.25%).
4. Fix the mapping: change the value of "07" to "closed_without_payment". Replay again (100%).
5. Canary 10%, then new.
6. Run the tests.

## Expected output
```
parity 100.00% over 400 requests; mismatched fields {}
mode=canary percent=10 served_by={'legacy': 356, 'new': 44}
$ pytest -q
8 passed
```

## Troubleshooting
- Parity below 99% -> Read 'examples' in the report: it names the claim and the field that differs

## Try it yourself
- Add a 'reserve_usd' rounding difference and see the gate catch it.
- Add per-field tolerance (dates within a day) to the comparison.

## What this lab covers
Replace a legacy capability safely with the strangler fig pattern: facade, shadow traffic, a parity gate and a canary.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order.

See `CHANGES.md` for what was corrected compared with the first version of these files.
