# A Streaming Chat UI with Citations and Source Links: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Backend (terminal 1)

```bash
cd backend && uv venv && uv pip install -r requirements.txt && cd ..
uvicorn backend.chat:app --port 8000
```

## 2. Look at the raw stream (terminal 2)

```bash
curl.exe --% -N -X POST http://127.0.0.1:8000/api/chat -H "content-type: application/json" -d "{\"question\":\"My VPN drops every few minutes at home on Wi-Fi. How do I fix it?\"}"
pytest -q backend
```

## 3. Front end (terminal 3)

```bash
cd web
cp .env.example .env.local
npm install
npm run dev
```

## Corrections (use these instead)

These replace the matching commands above, for Windows PowerShell and for the current tool versions.

- Instead of `cp .env.example .env.local`: copy .env.example .env.local.
