# An Evaluation Suite with Launch Thresholds Wired into CI: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Set up

```powershell
uv venv; .\.venv\Scripts\Activate.ps1
uv pip install -r requirements.txt
```

## 2. Run the suite

```powershell
python evals/run_all.py --baseline v1 --candidate v3
python evals/run_all.py --baseline v1 --candidate v3 --agent-runs data/agent_runs_fixed.jsonl
python evals/calibrate.py
python evals/harvest.py
pytest -q tests
```

## 3. Nightly run with the LLM judge (needs keys)

```powershell
uv run --env-file .env python evals/run_all.py --baseline v1 --candidate v3 --judge openai --agent-runs data/agent_runs_fixed.jsonl
uv run --env-file .env python evals/ragas_eval.py --llm --version v3
```
