# Changes to these exercise files

- `COMMANDS.md`: corrected; the corrected file is in this folder.
- `README.md`: ``uv venv`, activate it, then `uv pip install -r requirements.txt`` is now `uv venv; .venv\Scripts\activate (Windows) or source .venv/bin/activate, then uv pip install -r requirements.txt`.
- `demo_spec.md, README.md`: `cd web && npm install && npm run build` is now `cd web; npm install; npm run build`.
- `README.md`: `4. Use the web app. (no command to start it)` is now `start the claims API (uvicorn claims_api.app:app --port 8000, plus the payments mock on 8083 for approvals), npm run start in web, open http://localhost:3000`.
