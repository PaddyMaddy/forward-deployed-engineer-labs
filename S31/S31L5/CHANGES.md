# Changes to these exercise files

- `COMMANDS.md`: `HIDE_PAID=1 python replay.py` is now `$env:HIDE_PAID=1; python replay.py (then Remove-Item Env:HIDE_PAID before python replay.py)`. Bash inline variable; Windows PowerShell sets it with $env: and it stays set until removed.
- `COMMANDS.md`: `LEGACY_URL=http://127.0.0.1:8101 uvicorn invoice_service:app --port 8102` is now `$env:LEGACY_URL='http://127.0.0.1:8101'; uvicorn invoice_service:app --port 8102`. Bash inline variable; PowerShell syntax.
- `COMMANDS.md`: `curl http://127.0.0.1:8100/_stats` is now `curl.exe http://127.0.0.1:8100/_stats`. In Windows PowerShell 5.1 curl is an alias of Invoke-WebRequest.
