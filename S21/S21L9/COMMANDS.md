# Agentic RAG with a Single Agent vs Multiple Agents: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Run

```bash
python compare.py
pytest -q
```

## 2. Microsoft Agent Framework (key needed)

```bash
pip install agent-framework-core agent-framework-openai
$env:OPENAI_API_KEY="<your key>"
python maf_version.py
```

## Corrections (use these instead)

These replace the matching commands above, for Windows PowerShell and for the current tool versions.

- Add this step: `pip install -r requirements.txt; pip install numpy`.
