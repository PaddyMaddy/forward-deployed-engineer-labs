# Streaming Answers and Handoff to Human Agents: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.
The video runs in Windows PowerShell 5.1, where `curl` is another command: use `curl.exe`, and `--%` so the JSON quotes reach curl unchanged. bash forms are kept as notes.

## 1. Backend

```powershell
cd final/backend
$env:REDIS_URL="fakeredis://"
uvicorn app.main:app --port 8000
# in a second terminal: start conversation 1 (the stream below posts into it)
curl.exe --% -s --json "{\"customer_email\":\"lead-engineer@example.com\"}" localhost:8000/conversations
curl.exe --% -N -X POST localhost:8000/conversations/1/stream -H "Content-Type: application/json" -d "{\"text\":\"How long do refunds take?\"}"
# bash: REDIS_URL=fakeredis:// uvicorn app.main:app --port 8000
# bash: curl -N -X POST localhost:8000/conversations/1/stream -H 'Content-Type: application/json' -d '{"text":"How long do refunds take?"}'
```

## 2. Web

```powershell
cd ../web
copy .env.example .env.local    # optional: the API address defaults to http://localhost:8000
npm install
npm run build                   # the video builds; npm run dev serves the widget on port 3000
```

## 3. The hand-off with curl

```powershell
curl.exe --% -N --json "{\"text\":\"When will my order arrive?\"}" localhost:8000/conversations/1/stream
curl.exe --% -N --json "{\"text\":\"Where is it right now?\"}" localhost:8000/conversations/1/stream
curl.exe --% -N --json "{\"text\":\"Hello?\"}" localhost:8000/conversations/1/stream
curl.exe -s localhost:8000/agent/queue
curl.exe --% -s --json "{\"agent\":\"engagement-lead@example.com\"}" localhost:8000/agent/conversations/1/claim
curl.exe --% -s --json "{\"agent\":\"engagement-lead@example.com\",\"text\":\"Checking with the carrier now.\"}" localhost:8000/agent/conversations/1/reply
(curl.exe -s localhost:8000/conversations/1 | ConvertFrom-Json).messages | ft role,text
```

## 4. Tests

```powershell
cd ../backend; pytest -q
```