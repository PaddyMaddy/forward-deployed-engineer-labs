# Triaging an AI Incident, Rolling Back, Writing the Postmortem: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match Grafana, runbooks as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Handle an AI-specific incident end to end: detect a quality drop that availability alerts miss, find the change, mitigate with a gated rollback, and write the postmortem.

## What's inside
| Folder / file | What it is |
|---|---|
| `POSTMORTEM_TEMPLATE.md` | Blameless postmortem template |
| `golden.jsonl` | Golden questions for the smoke eval |
| `kb.json` | Knowledge-base articles (sample data) |
| `make_incident_data.py` | Generates the incident telemetry (sample data) |
| `postmortem.md` | Finished blameless postmortem |
| `pyproject.toml` | pytest settings |
| `rag.py` | Retrieval and answer step driven by a release's settings |
| `releases.json` | Release registry (current release and settings) |
| `requirements.txt` | Packages |
| `rollback.py` | Gated rollback with an audit entry |
| `smoke_eval.py` | Smoke eval gate for a release |
| `triage.py` | Finds anomalies, correlates changes, sets severity |
| `incident/` | Deploy and provider-status log |
| `runbooks/` | Runbook for AI answer incidents |
| `tests/` | Tests |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lectures "SLOs, Error Budgets, Alerts and a Disaster-Recovery Restore", "Incident Engineering: Triage, Postmortems and AI-Specific Incidents" (incident roles, severity)

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).

## Steps (same order as the video)
1. Read the runbook.
2. Run `triage.py`.
3. Run the smoke eval on v43 and v42.
4. Roll back with `rollback.py`.
5. Read `postmortem.md` and fill `POSTMORTEM_TEMPLATE.md` for an incident of your own.
6. Run `pytest -q`.

## Expected output
```
09:42-10:58 idk_rate           59%  retrieval quality drop  <- v43: retrieval: bigger chunks, stricter score threshold, body-only index
09:47-10:17 thumbs_down          9  answer quality complaints  <- v43: retrieval: bigger chunks, stricter score threshold, body-only index
10:05-10:12 provider_429         9  model API failure (rate limiting)  <- provider status page: model provider: elevated 429 rate limiting in one region
...
severity SEV2: about 2,723 extra 'I don't know' answers out of 12,033 requests
first action: runbooks/ai-answer-quality.md#1-retrieval-quality-drop -> consider rollback of v43

v43: hit rate 50%, 'I don't know' 50% -> FAIL (gate 90%)
rolled back v43 -> v42 (smoke eval 100%); audit entry written
```

## Troubleshooting
- rollback.py refuses -> The target release failed the smoke eval: pick an older one or fix forward
- You ran rollback twice -> Set "current" back to "v43" in releases.json to repeat the exercise

## Try it yourself
- Add a quality SLI ('I don't know' < 10%) to triage.py and alert on it.
- Make rollback.py refuse when the incident has no ticket id in --reason.

## What this lab covers
Handle an AI-specific incident end to end: detect a quality drop that availability alerts miss, find the change, mitigate with a gated rollback, and write the postmortem.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Setup (Windows PowerShell)
2. Triage
3. Evaluate and roll back
4. Tests

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- A step that needs an account, a paid resource, a live service or other people that are not part of the exercise files

See `CHANGES.md` for what was corrected compared with the first version of these files.
