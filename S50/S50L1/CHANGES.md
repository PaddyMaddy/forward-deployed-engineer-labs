# Changes to these exercise files

- `COMMANDS.md`: `REDIS_URL=fakeredis:// uvicorn app.main:app --port 8000` is now `$env:REDIS_URL="fakeredis://"; uvicorn app.main:app --port 8000`.
- `COMMANDS.md`: corrected; the corrected file is in this folder. In Windows PowerShell 5.1 curl is an alias of Invoke-WebRequest and single-quoted JSON loses its quotes on the way to curl.exe; curl.exe with --% passes the line unchanged; --json (curl 7.82+) = POST with Content-Type application/json.
- `COMMANDS.md`: corrected; the corrected file is in this folder.
- `COMMANDS.md`: `uv venv && source .venv/bin/activate` is now `uv venv; .venv\Scripts\activate`.
- Sample email addresses of the team are replaced with example addresses.
