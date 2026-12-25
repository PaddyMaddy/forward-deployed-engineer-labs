# The Platform Stack and RAG over Docs with Workflow Triggers: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.
Windows PowerShell versions (the video's terminal); macOS / Linux bash forms follow where they differ.

## 1. Full stack (Docker)

```powershell
docker compose up --build
```

## 2. Without Docker

```powershell
cd final/backend
uv venv; .venv\Scripts\activate
uv pip install -r requirements.txt
$env:REDIS_URL="fakeredis://"; uvicorn app.main:app --port 8000
```

In a second terminal, in `final/backend`:

```powershell
curl.exe --% -s --json "{\"customer_email\":\"lead-engineer@example.com\"}" localhost:8000/conversations
curl.exe --% -s --json "{\"text\":\"How long do refunds take?\"}" localhost:8000/conversations/1/messages
curl.exe --% -s --json "{\"text\":\"I want a refund for PM-ORD-1001\"}" localhost:8000/conversations/1/messages
curl.exe --% -s --json "{\"text\":\"Do you sell spaceships?\"}" localhost:8000/conversations/1/messages
```

bash:
```bash
uv venv && source .venv/bin/activate
REDIS_URL=fakeredis:// uvicorn app.main:app --port 8000
curl -X POST localhost:8000/conversations -H 'Content-Type: application/json' -d '{"customer_email":"lead-engineer@example.com"}'
curl -X POST localhost:8000/conversations/1/messages -H 'Content-Type: application/json' -d '{"text":"How long do refunds take?"}'
curl -X POST localhost:8000/conversations/1/messages -H 'Content-Type: application/json' -d '{"text":"I want a refund for PM-ORD-1001"}'
curl -X POST localhost:8000/conversations/1/messages -H 'Content-Type: application/json' -d '{"text":"Do you sell spaceships?"}'
```

## 3. Worker (with real Redis)

With `REDIS_URL=fakeredis://` the events live inside the API process, so a separate worker can't see them. Use the Docker stack, or the refund test, to see the result.

```powershell
python -m app.worker
```

## 4. Tests

```powershell
pytest -q
```
