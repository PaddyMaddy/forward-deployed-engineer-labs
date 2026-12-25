# Refactoring Messy Code with SOLID and Design Patterns: Exercise Files

> These files were run end to end when this course was made (November 2026) with the versions listed under Prerequisites. Newer versions usually work; if a command or output looks different, check the tool's current documentation.

## What you'll practice
Refactor legacy-style code safely: pin its behavior with a test, then separate its responsibilities with well-known patterns.

## What's inside
| Folder / file | What it is |
|---|---|
| `starter/` | The messy script as it is at the start. Work in this folder. |
| `final/` | The refactored code and its tests, to compare with your own. |
| `requirements.txt` | Packages |

## Prerequisites
- The lecture "Classes, Dataclasses, Pydantic, Generators and Context Managers"

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).

## Steps (same order as the video)
1. Run `starter/invoice_report.py`.
2. Write the characterization test.
3. Refactor step by step; run the test after each step.
4. Compare with `final/`.
5. Run `cd final && pytest -q`.

## Expected output
```
PM-INV-001 Paddy 10625.00
PM-INV-002 Maddy 2663.03
PM-INV-003 Acme Retail (sample) 4000.00
PM-INV-004 Nordic Parts (sample) 1428.00
TOTAL 18716.03
```

## Troubleshooting
- The characterization test fails by one cent -> The old code rounds floats; use the same rounding rule (ROUND_HALF_UP) in the new code

## Try it yourself
- Add a TieredRate tax rule (different rate above an amount).
- Write a JsonInvoices repository and use it without touching build_report().

## Corrections (use these instead)

These replace the matching commands above, for Windows PowerShell and for the current tool versions.

- Instead of `cd final && pytest -q`: cd final
pytest -q. Windows PowerShell 5.1 (the default VS Code terminal on Windows) has no && operator; run cd and the command as two lines.

## What this lab covers
Refactor legacy-style code safely: pin its behavior with a test, then separate its responsibilities with well-known patterns.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order.

See `CHANGES.md` for what was corrected compared with the first version of these files.
