# Changes to these exercise files

- `COMMANDS.md`: `sap.auth = ("ap.bot", "change-me-locally")` is now `sap.auth = ("ap.bot", os.environ["SAP_PASSWORD"])  (with import os; SAP_PASSWORD set once per terminal)`.
- `COMMANDS.md`: `api.post("/invoices/2/approve", headers=me).json()` is now `r = api.post("/invoices/2/approve", headers=me); r.status_code, r.json()`.
- `COMMANDS.md`: `(no line)` is now `[r["event"] for r in AuditLog(log).records()]`.
- `COMMANDS.md`: `(no line)` is now `api.get("/invoices/2").json()["status"], api.get("/exceptions").json()`.
- `COMMANDS.md`: `(no line)` is now `api.get("/invoices/2").json()["sap_document"]`.
- `COMMANDS.md`: `(no line)` is now `AuditLog(log).records()[10]`.
- `COMMANDS.md`: `(no line)` is now `exit()`.
- `COMMANDS.md`: `uv venv && source .venv/bin/activate` is now `uv venv; .venv\Scripts\activate`.
- `COMMANDS.md`: `SAP_BASE_URL=http://127.0.0.1:8082 uvicorn app.api:app --port 8000 / curl localhost:8000/...` is now `uvicorn app.api:app --port 8000 / curl.exe localhost:8000/...`.
- `COMMANDS.md`: `Run them from the top folder of these exercise files.` is now `Run them from the project folder (final in these exercise files).`.
- Sample email addresses of the team are replaced with example addresses.
