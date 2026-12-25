# Load Testing with k6 and Tuning AI Latency: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files, in Windows PowerShell. A setting made with `$env:` stays set in that terminal until you close it or remove it (`Remove-Item Env:MODEL`).

## 1. Baseline (two terminals)

```powershell
$env:MAX_CONCURRENCY=8; $env:LARGE_MS=900; uvicorn app:app --port 9941
k6 run --summary-export results/baseline.json k6/load.js
```

## 2. Tuned

```powershell
$env:MAX_CONCURRENCY=8; $env:MODEL='small'; $env:CACHE='memory'; uvicorn app:app --port 9941
k6 run --summary-export results/tuned.json k6/load.js
```

## 3. Capacity

```powershell
k6 run --summary-export results/stress.json k6/stress.js
python analyze.py results/baseline.json results/tuned.json
python analyze.py --capacity results/stress.json --peak 120 --hit-ratio 0.56
```

## 4. Two replicas and Redis (optional)

```powershell
$env:MAX_CONCURRENCY=8; $env:MODEL='small'; $env:CACHE='memory'; uvicorn app:app --port 9941 --workers 2
docker run -d -p 6379:6379 redis:8.12
pip install redis; $env:REDIS_URL='redis://localhost:6379/0'; $env:CACHE='redis'; $env:MODEL='small'; uvicorn app:app --port 9941 --workers 2
```

## 5. Tests

```powershell
pytest -q
```
