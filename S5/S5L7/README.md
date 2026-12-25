# pytest Fixtures, Mocking and API Regression Tests: Exercise Files

> These files were run end to end when this course was made (November 2026) with the versions listed under Prerequisites. Newer versions usually work; if a command or output looks different, check the tool's current documentation.

## What you'll practice
Write fast, reliable tests for code that calls an enterprise API, without needing the real system.

## What's inside
| Folder / file | What it is |
|---|---|
| `sn_client.py` | ServiceNow client under test |
| `mock_servicenow.py` | Local mock ServiceNow Table API |
| `tests/` | Shared fixtures |
| `pyproject.toml` | pytest settings |
| `requirements.txt` | Packages |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lectures "Cloud Accounts with Budgets, and ServiceNow, SAP, Salesforce Sandboxes" (mock ServiceNow), "Async I/O Done Right and a Practical Complexity Refresh"

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).

## Steps (same order as the video)
1. Read `sn_client.py`.
2. Read `tests/conftest.py`.
3. Run the unit tests.
4. Run the regression tests.
5. Break the client on purpose (drop `^ORDERBYnumber`) and watch the exact-query test catch it.

## Expected output
```
$ pytest -q tests/test_unit.py
......                                                                   [100%]
6 passed in 0.02s
$ pytest -q
........                                                                 [100%]
8 passed in 0.23s
```

## Troubleshooting
- Tests sleep for seconds -> Pass `sleep=` a no-op or a list's append, as the fixtures do
- Golden test fails after you changed sample data -> Update the golden file only when the change is intended, and review the diff

## Try it yourself
- Add a test for a TransportError followed by success.
- Record a real PDI answer (with your own instance) as a second golden file.

## What this lab covers
Write fast, reliable tests for code that calls an enterprise API, without needing the real system.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Run
2. Corrections (use these instead)

See `CHANGES.md` for what was corrected compared with the first version of these files.
