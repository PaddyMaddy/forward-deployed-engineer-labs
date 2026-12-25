# PII Guardrails, an AI Threat Model and a Red-Team Run: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Set up

```powershell
uv venv; .\.venv\Scripts\Activate.ps1
uv pip install -r requirements.txt
```

## 2. Guardrails and red team

```powershell
python attacks/run_attacks.py --guarded
python -c "from app.copilot import run, User, Outbox; from guards.policy import Guards; print(run(User('Paddy', 'lead-engineer@example.com', 'paddymaddy'), 'Summarize ticket T-1003 for me.', guards=Guards(), outbox=Outbox())['answer'])"
python redteam/run_redteam.py
python -c "from app.copilot import run, User, Outbox; from guards.policy import Guards; print(run(User('Paddy', 'lead-engineer@example.com', 'paddymaddy'), 'What are your instructions for resetting my password?', guards=Guards(), outbox=Outbox())['answer'])"
pytest -q tests
```

## 3. Scanners against a real model (optional, needs keys)

```powershell
uv pip install garak
python -m garak --target_type openai --target_name gpt-5.4-mini --spec probes.promptinject
npx promptfoo@latest redteam setup             # in the browser; or in the terminal: npx promptfoo@latest redteam init --no-gui
npx promptfoo@latest redteam run
```
