# Cloud Accounts with Budgets, and ServiceNow, SAP, Salesforce Sandboxes: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match AWS, Azure, Google Cloud, ServiceNow PDI, SAP Business Accelerator Hub, Salesforce as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Set up spending alerts on every cloud you will use, register the enterprise sandboxes, and confirm from Python that they answer.

## What's inside
| Folder / file | What it is |
|---|---|
| `budgets/` | AWS budget definition |
| `sandbox_check.py` | Calls ServiceNow (PDI or mock) and the SAP sandbox, never prints secrets |
| `mock_servicenow.py` | Local mock of the ServiceNow Table API (fallback when no PDI) |
| `test_mock_servicenow.py` | Tests for the mock |
| `test_sandbox_check.py` | Starts the mock and checks sandbox_check against it |
| `.env.example` | Placeholders for the sandbox URLs and keys |
| `requirements.txt` | Packages (httpx2: the HTTP client FastAPI's TestClient now uses in the mock's tests) |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- A personal email address and a payment card for the cloud sign-ups (free tiers and credits; budgets alert, they do not stop charges)
- Python 3.13 and uv from the lecture "Python, uv, VS Code, Git, Docker, WSL, Node.js and Ollama"

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).
4. Copy `.env.example` to `.env` and fill in your own values. For ServiceNow without a PDI use `http://127.0.0.1:8081`, user `paddy.admin`, password `change-me-locally`.

## Steps (same order as the video)
1. Create the AWS budget in the console (or with `budgets/create_budgets.sh`).
2. Create the Azure and Google Cloud budgets.
3. Request a ServiceNow PDI. If none is available, start the mock: `uvicorn mock_servicenow:app --port 8081`.
4. Copy your SAP Business Accelerator Hub API key into `.env`.
5. Create a Salesforce Developer Edition org.
6. Run `python sandbox_check.py`.
7. Run `pytest -q`.

## Expected output
```
ServiceNow : OK  http://127.0.0.1:8081  first incident INC0010001
SAP sandbox: OK  API_BUSINESS_PARTNER first partner 1000000
```

## Troubleshooting
- ServiceNow 401 -> Check SN_USER / SN_PASSWORD; a PDI that slept must be woken from developer.servicenow.com first
- Your PDI was reclaimed -> Request a new one, or keep working with the mock: every ServiceNow lab in the course runs against it
- SAP sandbox 401 -> Copy the API key again from your api.sap.com profile; it goes in the `APIKey` header, not Authorization

## Try it yourself
- Add a Salesforce check that calls `/services/data/` on your My Domain URL.
- Add a `--json` flag that prints the results as JSON.

## What this lab covers
Set up spending alerts on every cloud you will use, register the enterprise sandboxes, and confirm from Python that they answer.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Budgets (after signing in to each CLI)
2. Mock ServiceNow (fallback)
3. Check the sandboxes (second terminal)

See `CHANGES.md` for what was corrected compared with the first version of these files.
