# Agentic RAG with a Single Agent vs Multiple Agents: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.


**Also run:**

```
pip install -r requirements.txt; pip install numpy
```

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
