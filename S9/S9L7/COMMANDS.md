# Rate Limiting, Timeouts, Idempotency and Redis Caching: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Run both services

```bash
uvicorn app.kb_service:app --port 8001
KB_URL=http://127.0.0.1:8001 KB_DEADLINE_S=2 uvicorn app.main:app --port 8000
```

## 2. Try it

```bash
curl -i -X POST http://127.0.0.1:8000/v1/tickets -H 'Content-Type: application/json' -H 'Idempotency-Key: 7d0c-4f1e-retry' -d '{"title":"VPN drops every 10 minutes","requester":"lead-engineer@example.com"}'
curl -i 'http://127.0.0.1:8000/v1/kb/search?q=vpn'
curl -X POST 'http://127.0.0.1:8001/_chaos?fail_next=2'
curl -X POST 'http://127.0.0.1:8001/_chaos?delay_s=4'
```

## 3. Test

```bash
pytest -q
```
