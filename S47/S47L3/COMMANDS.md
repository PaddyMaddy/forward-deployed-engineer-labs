# Golden Dataset, RAGAS Launch Thresholds, Tracing and SLO Dashboards: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.
Windows PowerShell versions (the video's terminal); macOS / Linux bash forms follow each block where they differ.

## 1. Setup

```powershell
cd final/backend
uv venv; .venv\Scripts\activate
uv pip install -r requirements.txt
```
bash: `uv venv && source .venv/bin/activate`

## 2. Evaluate and gate

```powershell
cd ..
python eval/run_eval.py
echo $LASTEXITCODE
python eval/ragas_llm_eval.py   # needs OPENAI_API_KEY and: uv pip install openai
```
bash: `echo $?`

## 3. Tests

```powershell
cd backend; pytest -q
```
bash: `cd backend && pytest -q`

## 4. Tracing and dashboards

```powershell
$env:LANGFUSE_PUBLIC_KEY="..."; $env:LANGFUSE_SECRET_KEY="..."; $env:LANGFUSE_HOST="https://cloud.langfuse.com"
$env:AUTH_MODE="dev"; uvicorn app.main:app --port 8000
(curl.exe -s localhost:8000/metrics) -match "^copilot_"
docker compose -f ../observability/docker-compose.yml up -d
```
bash:
```bash
export LANGFUSE_PUBLIC_KEY=... LANGFUSE_SECRET_KEY=... LANGFUSE_HOST=https://cloud.langfuse.com
AUTH_MODE=dev uvicorn app.main:app --port 8000
curl -s localhost:8000/metrics | grep copilot_
docker compose -f ../observability/docker-compose.yml up -d
```
