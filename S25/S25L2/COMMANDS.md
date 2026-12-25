# Prompt Versioning and Tracing with Langfuse, MLflow, LangSmith: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Set up

```powershell
uv venv; .\.venv\Scripts\Activate.ps1
uv pip install -r requirements.txt
```

## 2. MLflow (local)

```powershell
python mlflow_tracking.py
mlflow ui --backend-store-uri sqlite:///mlflow.db --port 5000
```

## 3. Langfuse and LangSmith (accounts)

```powershell
cp .env.example .env   # then fill in your keys
uv run --env-file .env python langfuse_tracing.py
uv run --env-file .env python langsmith_tracing.py
```

## 4. Tests

```powershell
pytest -q tests
```
