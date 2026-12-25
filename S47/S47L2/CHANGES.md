# Changes to these exercise files

- `COMMANDS.md`: `AUTH_MODE=dev uvicorn app.main:app --port 8000` is now `$env:AUTH_MODE="dev"; uvicorn app.main:app --port 8000`.
- `COMMANDS.md`: corrected; the corrected file is in this folder.
- `COMMANDS.md`: `uv venv && source .venv/bin/activate` is now `uv venv; .venv\Scripts\activate`.
- `COMMANDS.md`: `AUTH_MODE=entra uvicorn app.main:app --port 8000` is now `$env:AUTH_MODE="entra"; uvicorn app.main:app --port 8000`.
- Sample email addresses of the team are replaced with example addresses.
