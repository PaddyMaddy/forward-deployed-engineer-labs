# RAGAS Metrics and Agent Task-Success and Tool-Choice Evals: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Set up

```bash
uv venv && source .venv/bin/activate
uv pip install -r requirements.txt
```

## 2. RAG and agent evals

```bash
python evals/retrieval_metrics.py
python evals/ragas_eval.py
python evals/agent_eval.py
pytest -q tests
```

## 3. With an LLM and the platforms (optional)

```bash
uv run --env-file .env python evals/ragas_eval.py --llm
uv run --env-file .env python evals/upload_langsmith.py
uv run --env-file .env python evals/upload_langfuse.py
```
