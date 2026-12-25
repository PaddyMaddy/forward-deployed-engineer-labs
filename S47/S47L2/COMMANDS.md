# A Next.js Chat UI with Sources, SSO and Tenant Filters: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.
Each block has the Windows PowerShell form first, then the macOS / Linux (bash) form.

## 1. Backend

Windows PowerShell:

```powershell
cd final/backend
uv venv; .venv\Scripts\activate
uv pip install -r requirements.txt
pytest -q
$env:AUTH_MODE="dev"; uvicorn app.main:app --port 8000
```

macOS / Linux:

```bash
cd final/backend
uv venv && source .venv/bin/activate
uv pip install -r requirements.txt
pytest -q
AUTH_MODE=dev uvicorn app.main:app --port 8000
```

In a second terminal, ask the hotel question as Paddy with only the compensation bands document in the filter. The answer is the usual abstention:

Windows PowerShell (`curl.exe`, because `curl` is another command in Windows PowerShell; `--%` passes the rest of the line to curl unchanged):

```powershell
curl.exe --% -X POST localhost:8000/ask -H "Content-Type: application/json" -H "X-User: lead-engineer@example.com" -H "X-Tenant: paddymaddy" -H "X-Groups: all-staff" -d "{\"question\":\"What is the hotel limit per night?\",\"doc_filter\":[\"POL-HR-004\"]}"
```

macOS / Linux:

```bash
curl -X POST localhost:8000/ask -H "Content-Type: application/json" -H "X-User: lead-engineer@example.com" -H "X-Tenant: paddymaddy" -H "X-Groups: all-staff" -d '{"question":"What is the hotel limit per night?","doc_filter":["POL-HR-004"]}'
```

## 2. Frontend (Node.js 22 LTS or later)

From the backend folder (the second terminal of step 1):

```powershell
cd ../frontend
cp .env.example .env.local
npm install
npm run typecheck
npm run build
npm run dev
```

(`cp` works in PowerShell and bash. The video runs `npm install` and `npm run build`; `.env.local` is only needed for `npm run dev`.)

## 3. Entra sign-in (with your tenant)

```powershell
# set NEXT_PUBLIC_AUTH_MODE=entra, NEXT_PUBLIC_ENTRA_CLIENT_ID, NEXT_PUBLIC_ENTRA_TENANT_ID in .env.local
# set your tenant and group IDs in config/tenants.json
$env:AUTH_MODE="entra"; uvicorn app.main:app --port 8000
```

macOS / Linux:

```bash
AUTH_MODE=entra uvicorn app.main:app --port 8000
```
