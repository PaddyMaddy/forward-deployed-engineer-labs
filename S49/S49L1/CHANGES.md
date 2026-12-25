# Changes to these exercise files

- `COMMANDS.md`: `## 2. Run against the in-process mock (python run.py ... --mock x3) before ## 3. Run as separate services (uvicorn, servicenow_mcp --http, npx inspector)` is now `## 2. Run as separate services, then ## 3. Run the team against the in-process mock`.
- `COMMANDS.md`: `uv venv && source .venv/bin/activate` is now `uv venv; .venv\Scripts\activate`.
- `COMMANDS.md`: `SN_BASE_URL=http://127.0.0.1:8081 python run.py INC0010002` is now `$env:SN_BASE_URL = "http://127.0.0.1:8081"; python run.py INC0010002`.
- `COMMANDS.md`: `Run them from the top folder of these exercise files.` is now `Run them from the project folder (final in these exercise files).`.
- `COMMANDS.md`: corrected; the corrected file is in this folder.
