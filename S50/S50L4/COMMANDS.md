# OpenTelemetry Traces, SLOs and Alerting: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.
The video runs in Windows PowerShell; bash forms are kept as notes.

## 1. Tests and report

```powershell
cd final/backend
pytest -q tests/test_telemetry.py
cd ..; python scripts/slo_report.py data/requests-sample.csv    # bash: cd .. && python scripts/slo_report.py data/requests-sample.csv
cd backend; pytest -q
```

## 2. With a Collector

```powershell
# from final/
docker run -p 4318:4318 -e GRAFANA_OTLP_ENDPOINT=http://127.0.0.1:9 -e GRAFANA_OTLP_TOKEN=unused -v $PWD/observability/otel-collector.yaml:/etc/otelcol-contrib/config.yaml otel/opentelemetry-collector-contrib:0.166.0
# in a second terminal, from final/backend
$env:OTEL_EXPORTER_OTLP_ENDPOINT="http://localhost:4318"
$env:REDIS_URL="fakeredis://"
uvicorn app.main:app --port 8000
# bash: OTEL_EXPORTER_OTLP_ENDPOINT=http://localhost:4318 REDIS_URL=fakeredis:// uvicorn app.main:app --port 8000
```