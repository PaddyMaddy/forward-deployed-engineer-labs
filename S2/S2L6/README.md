# Storing LLM Keys Safely and Capping API Spend: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match OpenAI API, Anthropic API, Gemini API, .env, cloud secret managers as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Store API keys safely, set provider spend limits, and add a local guard that refuses a call that would go over your monthly budget.

## What's inside
| Folder / file | What it is |
|---|---|
| `.env.example` | Key placeholders and the local budget |
| `.gitignore` | Keeps .env and the ledger out of git |
| `settings.py` | Loads keys from .env, masks them everywhere |
| `spend_guard.py` | Local budget guard: check before, record after |
| `prices.json` | Sample per-model prices for the exercise |
| `test_keys_and_spend.py` | Tests: masking and blocking |
| `requirements.txt` | Packages |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- Accounts on the OpenAI, Anthropic and Google AI Studio platforms with billing set up (for the console part)
- Python 3.13 and uv

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).
4. Copy `.env.example` to `.env` and paste your own keys (or dummy values to practise).

## Steps (same order as the video)
1. Create a project key on each provider and set its spend limit in the console.
2. Put the keys in `.env`; confirm `git check-ignore -v .env`.
3. Run `python settings.py` and see the masked keys.
4. Read `spend_guard.py`.
5. Run `python spend_guard.py` and see the fourth call blocked.
6. Run `pytest -q`.

## Expected output
```
call 1: allowed (estimate $0.0030), month total $0.0026
call 2: allowed (estimate $0.0030), month total $0.0052
call 3: allowed (estimate $0.0030), month total $0.0078
call 4: Blocked: $0.0078 spent + $0.0030 estimated > $0.01 budget for 2026-11
call 5: Blocked: ...
(the month shown is the month you run it in)
```

## Troubleshooting
- The guard blocks at once -> Delete `usage_ledger.json` to start a new month's ledger for the exercise
- KeyError: No price for model -> Add the model and its current prices to `prices.json`
- A key was committed by mistake -> Revoke it in the provider console now, create a new one, then remove the file from git history

## Try it yourself
- Wrap a real SDK call: `guard.check(...)`, call the API, then `guard.record(...)` with `response.usage`.
- Add a daily budget next to the monthly one.

## What this lab covers
Store API keys safely, set provider spend limits, and add a local guard that refuses a call that would go over your monthly budget.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Set up
2. Check git ignores the keys
3. Run
4. Corrections (use these instead)

See `CHANGES.md` for what was corrected compared with the first version of these files.
