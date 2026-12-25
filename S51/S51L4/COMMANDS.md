# The Full-Stack Claims App and Its SAP, ServiceNow, Legacy Integrations: Commands

Every command shown in the video, in the video's order. Run them from the project folder (`final` in these exercise files): it holds claims_api, mcp_server, integrations, scripts and web.
Windows PowerShell first; the bash form (macOS / Linux) follows each block.

## 1. Setup

```powershell
cd final
uv venv; .venv\Scripts\activate
uv pip install -r requirements.txt
```

```bash
cd final
uv venv && source .venv/bin/activate
uv pip install -r requirements.txt
```

For the web app: Node.js 22 LTS or later.

## 2. The MCP server (terminal 1)

```powershell
python -m mcp_server.claims_tools
```

(bash: the same line.) It serves the four tools over standard input and output and prints nothing while it waits for a client: leave it running, or stop it with Ctrl+C.

## 3. The whole flow in one process (terminal 2)

```powershell
python scripts/demo_flow.py
```

(bash: the same line.)

## 4. The claims web app

```powershell
cd web; npm install; npm run build
```

```bash
cd web && npm install && npm run build
```

To use it in a browser, start the claims API in the project folder (`uvicorn claims_api.app:app --port 8000`; for approvals also `uvicorn integrations.mock_payments:app --port 8083`), then in `web` run `npm run start` and open http://localhost:3000. The pages call the API at `NEXT_PUBLIC_API_URL` (default http://localhost:8000).

## 5. Tests (project folder)

```powershell
pytest -q
```

(bash: the same line.)

## Corrections (use these instead)

These replace the matching commands above, for Windows PowerShell and for the current tool versions.

- Instead of `cd web && npm install && npm run build`: `cd web; npm install; npm run build`.
- Instead of `4. Use the web app. (no command to start it)`: start the claims API (uvicorn claims_api.app:app --port 8000, plus the payments mock on 8083 for approvals), npm run start in web, open http://localhost:3000.
