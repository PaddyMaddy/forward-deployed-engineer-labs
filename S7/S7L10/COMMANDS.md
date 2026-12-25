# An Enterprise Data Analytics API with SQL and Python: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Tour and server

```bash
python load_data.py
python load_data.py --serve
curl -i "http://127.0.0.1:8000/kpis/sla?as_of=2026-11-30T00:00:00Z&days=30"
curl "http://127.0.0.1:8000/customers/top?as_of=2026-11-30T00:00:00Z&limit=500"
```

## 2. With your own services

```bash
export DATABASE_URL=postgresql://postgres:change-me@localhost:5432/postgres
export REDIS_URL=redis://localhost:6379/0
uvicorn analytics.api:app --port 8000
```

## 3. Tests

```bash
pytest -q
```
