# Tool Calling Across Providers with Retries, Fallback and Key Safety: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Setup

```bash
pip install -r requirements.txt
Copy-Item .env.example .env   # fill only what you have
```

## 2. Offline

```bash
python demo.py
python litellm_router.py
cd tests; pytest -q
```

## 3. Tools over HTTP against the local mock

```bash
uvicorn mock_servicenow:app --port 9420
python -c "from tools import Toolbox, servicenow; print(Toolbox(servicenow()).run('get_incident', {'number': 'INC0010002'}))"
```

## 4. Live run (needs an OpenAI key; fill .env first)

```bash
set -a; source .env; set +a   # load .env into this terminal (Git Bash, macOS, Linux)
python live_run.py INC0010002
```
