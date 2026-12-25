# A Lab Health Check Script for Every Tool, Account and Key: Exercise Files

> These files were run end to end when this course was made (November 2026) with the versions listed under Prerequisites. Newer versions usually work; if a command or output looks different, check the tool's current documentation.

## What you'll practice
Build a single command that tells you whether your lab is ready: tools, keys, git safety and live API access.

## What's inside
| Folder / file | What it is |
|---|---|
| `lab_health.py` | The health check |
| `test_lab_health.py` | Tests with a mock HTTP transport |
| `.env.example` | Key placeholders |
| `.gitignore` | Keeps .env out of git |
| `requirements.txt` | Packages |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The toolchain from the lecture "Python, uv, VS Code, Git, Docker, WSL, Node.js and Ollama" and the keys from the lecture "Storing LLM Keys Safely and Capping API Spend" (`.env`)
- Optional: the mock ServiceNow from the lecture "Cloud Accounts with Budgets, and ServiceNow, SAP, Salesforce Sandboxes" running on port 8081

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).
4. Copy `.env.example` to `.env` and add your keys.

## Steps (same order as the video)
1. Read `lab_health.py`.
2. Run `python lab_health.py` (offline checks).
3. Try the git check: `git init`, `git add .env` (git refuses, because `.gitignore` lists it), `git add -f .env`, run again, then `git rm --cached .env`.
4. Run `python lab_health.py --live`.
5. Run `pytest -q`.

## Expected output
```
[OK  ] tool  python             found
[OK  ] tool  uv                 found
...
[OK  ] key   OPENAI_API_KEY     set (hidden)
[OK  ] git   .env               not tracked

13/14 checks OK, 0 required failure(s)
```

## Troubleshooting
- Anthropic HTTP 401 -> The key is wrong or revoked; create a new one in the Claude Console
- Gemini HTTP 403 -> The API is not enabled for that key's project, or the key is restricted
- ServiceNow ConnectError -> Start the mock (`uvicorn mock_servicenow:app --port 8081`) or wake your PDI

## Try it yourself
- Add a check that Docker can actually run a container (`docker run --rm hello-world`).
- Write the results to `lab_health.json` for CI.

## What this lab covers
Build a single command that tells you whether your lab is ready: tools, keys, git safety and live API access.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Set up
2. Run
3. Corrections (use these instead)

See `CHANGES.md` for what was corrected compared with the first version of these files.
