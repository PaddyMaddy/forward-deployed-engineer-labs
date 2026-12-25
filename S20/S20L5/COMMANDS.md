# API, Database and File Tools with Structured JSON Outputs: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Set up

```bash
python -m venv .venv; .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python setup_db.py
```

## 2. OpenAI Agents SDK

```bash
python openai_agents_app.py
python openai_agents_app.py --live
```

## 3. Claude Agent SDK

```bash
python claude_agent_app.py --local
python claude_agent_app.py
```

## 4. Test

```bash
pytest -q
```
