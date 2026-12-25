# An AI Assistant Web App Connected to a Backend API: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Python setup

```bash
uv venv
uv pip install -r requirements.txt
```

## 2. Terminal 1: backend

```bash
uvicorn backend.main:app --port 8000
pytest -q backend
```

## 3. Terminal 2: web app

```bash
cd web
cp .env.example .env.local
npm install
npm run dev
npm run build
```

## 4. Terminal 3: operator console

```bash
$env:API_BASE_URL="http://127.0.0.1:8000"; python ops_tools/console.py
```

## 5. Terminal 4: dashboard

```bash
$env:API_BASE_URL="http://127.0.0.1:8000"; streamlit run ops_tools/dashboard.py
pytest -q ops_tools
```

## Corrections (use these instead)

These replace the matching commands above, for Windows PowerShell and for the current tool versions.

- Instead of `cp .env.example .env.local`: copy .env.example .env.local. Used the cmd copy command on Windows (cp also works as a PowerShell alias).
