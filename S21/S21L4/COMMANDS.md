# Supervisor and Specialist Agents in LangGraph and CrewAI: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Run

```bash
python supervisor.py
python single_agent.py
pytest -q
```

## 2. CrewAI (separate venv, key needed)

```bash
python -m venv .venv-crew
.\.venv-crew\Scripts\pip install crewai
$env:OPENAI_API_KEY="<your key>"
.\.venv-crew\Scripts\python crew.py
```
