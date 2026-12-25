# Next.js Components, Routing, Forms, Tables and API Calls: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Backend (terminal 1)

```bash
cd backend && uv venv && uv pip install -r requirements.txt && cd ..
uvicorn backend.main:app --port 8000
pytest -q backend
```

## 2. Front end (terminal 2)

```bash
cd web
cp .env.example .env.local
npm install
npm run dev
npm run build && npm start
```

## Corrections (use these instead)

These replace the matching commands above, for Windows PowerShell and for the current tool versions.

- Instead of `cp .env.example .env.local`: copy .env.example .env.local.
