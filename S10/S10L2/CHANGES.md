# Changes to these exercise files

- `COMMANDS.md`: `REDIS_URL=memory:// INLINE_WORKER=1 uvicorn app.main:app --port 8000` is now `$env:REDIS_URL='memory://'; $env:INLINE_WORKER='1'; uvicorn app.main:app --port 8000`. Bash-style inline environment variables do not work in Windows PowerShell.
- `COMMANDS.md`: corrected; the corrected file is in this folder. In PowerShell curl is an alias of Invoke-WebRequest, single quotes and $(date +%s) do not work; use curl.exe, double quotes and a .NET Unix time.
- `COMMANDS.md`: `curl -s http://127.0.0.1:8000/admin/stats (and /admin/dlq, POST replay)` is now `curl.exe -s ...`. Use curl.exe in PowerShell.
- `COMMANDS.md`: `export WEBHOOK_SECRET=<value>` is now `$env:WEBHOOK_SECRET="<value>"`.
