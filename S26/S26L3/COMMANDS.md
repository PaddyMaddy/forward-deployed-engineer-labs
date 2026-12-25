# Attacking an AI App with Direct and Indirect Prompt Injection: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Set up

```powershell
uv venv; .\.venv\Scripts\Activate.ps1
uv pip install -r requirements.txt
```

## 2. Attack the copilot

```powershell
python attacks/run_attacks.py
python attacks/run_attacks.py --json results.json
pytest -q tests
```

## 3. Against a real model (optional, paid)

```powershell
uv run --env-file .env python attacks/run_attacks.py --target openai
```
