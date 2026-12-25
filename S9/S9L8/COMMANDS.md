# Background Jobs, Streaming Responses and API Integration Tests: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Run (needs a Redis)

```bash
export REDIS_URL=redis://127.0.0.1:6379/0
uvicorn app.main:app --port 8000
python worker.py
```

## 2. Try it

```bash
curl -i -X POST http://127.0.0.1:8000/v1/reports -H 'Content-Type: application/json' -d '{"status":"open","step_delay_s":0.2}'
curl -N http://127.0.0.1:8000/v1/jobs/<job_id>/events
curl http://127.0.0.1:8000/v1/reports/<job_id>.csv
curl 'http://127.0.0.1:8000/v1/tickets/export.csv?rows=5'
```

## 3. Integration tests (no Redis needed)

```bash
pytest -q
```
