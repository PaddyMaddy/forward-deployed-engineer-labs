# Triaging an AI Incident, Rolling Back, Writing the Postmortem: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 0. Setup (Windows PowerShell)

```powershell
uv venv; .venv\Scripts\activate
uv pip install -r requirements.txt
```

## 1. Triage

```bash
python make_incident_data.py
python triage.py incident/metrics.csv incident/deploys.jsonl
```

`make_incident_data.py` only rewrites `incident/metrics.csv` with the same sample data (the video skips it).

## 2. Evaluate and roll back

```bash
python smoke_eval.py --release v43
python smoke_eval.py --release v42
python rollback.py --to v42 --by Paddy --reason "INC-2026-1130: retrieval quality drop after v43"
```

The gate in action: ask for a rollback to the failing release, and the tool refuses.

```bash
python rollback.py --to v43 --by Paddy --reason "gate check"
```

## 3. Tests

```bash
pytest -q
```

The tests use their own copy of `releases.json` with the current release set back to v43, so they pass before and after your rollback.
