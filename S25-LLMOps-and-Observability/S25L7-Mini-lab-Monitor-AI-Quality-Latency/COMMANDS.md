# Monitor AI Quality, Latency, Errors and Token Cost: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Set up

```powershell
uv venv; .\.venv\Scripts\Activate.ps1
uv pip install -r requirements.txt
```

## 2. Run the lab and check the alerts

```powershell
python run_lab.py --port 9653 --check
$env:OTEL_EXPORT='console'; python run_lab.py --port 9653; Remove-Item Env:OTEL_EXPORT
pytest -q tests
```

## 3. With Prometheus and Grafana (Docker)

```powershell
docker compose up -d
python run_lab.py --port 9464 --hold 600
```
