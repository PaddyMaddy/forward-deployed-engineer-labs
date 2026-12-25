# Attack a Copilot, Add Guardrails and Re-Test: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Set up

```powershell
uv venv; .\.venv\Scripts\Activate.ps1
uv pip install -r requirements.txt
```

## 2. Attack, guard, re-test

```powershell
python attacks/run_attacks.py
python retest.py --guards starter
python retest.py
python redteam/run_redteam.py
pytest -q tests
```

## 3. Against a real model (optional, paid)

```powershell
uv run --env-file .env python attacks/run_attacks.py --guarded --target openai
```
