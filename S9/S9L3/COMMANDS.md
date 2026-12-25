# A CRUD API with FastAPI: Methods, Status Codes, Versions, OpenAPI: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Run

```bash
fastapi dev app/main.py
```

## 2. Try it with curl

```bash
curl -i -X POST http://127.0.0.1:8000/v1/tickets -H 'Content-Type: application/json' -d '{"title":"VPN drops every 10 minutes","requester":"lead-engineer@example.com","priority":"P2"}'
curl -X PATCH http://127.0.0.1:8000/v1/tickets/1001 -H 'Content-Type: application/json' -d '{"status":"in_progress"}'
curl -i http://127.0.0.1:8000/v1/tickets/9999
curl -i -X DELETE http://127.0.0.1:8000/v1/tickets/1001
curl -u paddy http://127.0.0.1:8000/v1/admin/stats  (curl asks for the password, which is not shown)
curl http://127.0.0.1:8000/openapi.json -o openapi.json
```

## 3. Test

```bash
pytest -q
```
