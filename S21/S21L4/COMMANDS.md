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
.venv-crew/bin/pip install crewai
$env:OPENAI_API_KEY="<your key>"
.venv-crew/bin/python crew.py
```

## Corrections (use these instead)

These replace the matching commands above, for Windows PowerShell and for the current tool versions.

- Instead of `.venv-crew/bin/pip install crewai`: .\.venv-crew\Scripts\pip install crewai. Windows venv layout.
- Instead of `.venv-crew/bin/python crew.py`: .\.venv-crew\Scripts\python crew.py. Windows venv layout.
