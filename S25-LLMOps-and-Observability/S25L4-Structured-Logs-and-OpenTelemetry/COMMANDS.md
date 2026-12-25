# Structured Logs and OpenTelemetry GenAI Traces into Grafana: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Set up

```powershell
uv venv; .\.venv\Scripts\Activate.ps1
uv pip install -r requirements.txt
```

## 2. Console and Prometheus (no Docker)

```powershell
python run_traffic.py --requests 10
python run_traffic.py --requests 10 --prometheus 9464 --hold 60
curl.exe -s localhost:9464/metrics | Select-String gen_ai
```

## 3. Grafana stack (Docker)

```powershell
docker compose up -d
$env:OTEL_EXPORT='otlp'; $env:OTEL_EXPORTER_OTLP_ENDPOINT='http://localhost:4318'; python run_traffic.py --requests 200; Remove-Item Env:OTEL_EXPORT, Env:OTEL_EXPORTER_OTLP_ENDPOINT
# open http://localhost:3000
```

## 4. Tests

```powershell
pytest -q tests
```
