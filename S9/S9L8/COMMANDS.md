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

## Corrections (use these instead)

These replace the matching commands above, for Windows PowerShell and for the current tool versions.

- Instead of `curl -N http://127.0.0.1:8000/v1/jobs/<job_id>/events (typed after the POST)`: J=$(curl -s -X POST http://127.0.0.1:8000/v1/reports -H 'Content-Type: application/json' -d '{"status":"open","step_delay_s":1}' | grep -o '[0-9a-f]\{12\}'); curl -N http://127.0.0.1:8000/v1/jobs/$J/events. With step_delay_s 0.2 the job finishes in under a second, so connecting by hand shows only 'done'. Submitting and following in one line, with a 1 s step, shows progress 25, 50, 75, 100.
