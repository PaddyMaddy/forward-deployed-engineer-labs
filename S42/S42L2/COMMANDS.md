# SLOs, Error Budgets, Alerts and a Disaster-Recovery Restore: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Set up

```bash
uv venv && source .venv/bin/activate
uv pip install -r requirements.txt
```

Windows PowerShell:

```powershell
uv venv; .venv\Scripts\activate
uv pip install -r requirements.txt
```

## 2. Error budget and alerts

```bash
python slo_calc.py budget
python gen_rules.py > prometheus/slo-rules.yml
python burn_replay.py
```

Windows PowerShell (Windows PowerShell 5.1 writes `>` output as UTF-16, which the tests and Prometheus can't read; `Set-Content` writes plain text):

```powershell
python slo_calc.py budget
python gen_rules.py | Set-Content prometheus/slo-rules.yml
python burn_replay.py
```

## 3. Live SLI (two terminals)

```bash
MODEL_ERROR_RATE=0.03 LARGE_MS=120 uvicorn app:app --port 9931
python traffic.py --url http://127.0.0.1:9931 --n 400
python slo_calc.py scrape http://127.0.0.1:9931/metrics
```

## 4. Windows PowerShell: start the service

```powershell
$env:MODEL_ERROR_RATE='0.03'; $env:LARGE_MS='120'; uvicorn app:app --port 9931
```

Then, in a second terminal (`--url` can be left out: 127.0.0.1:9931 is the default):

```powershell
python traffic.py --n 400
python slo_calc.py scrape http://127.0.0.1:9931/metrics
```

The fake model fails at random and the 20 parallel requests interleave differently on every run, so your count of 503 answers changes from run to run (about 12 to 20 of 400); the burn-rate maths that follows is the same.

## 5. Prometheus and Grafana in Docker (optional)

```bash
docker run -d --name prom -p 9090:9090 -v ${PWD}/prometheus:/etc/prometheus prom/prometheus:v3.16.0
docker run -d --name grafana -p 3000:3000 grafana/grafana:13.3.2
```

## 6. DR drill and tests

```bash
python restore_drill.py
pytest -q
```
