# Changes to these exercise files

- `COMMANDS.md`: `uv venv && source .venv/bin/activate` is now `uv venv; .\.venv\Scripts\Activate.ps1`. Windows PowerShell 5.1 has no && or source; venv activation uses Scripts\Activate.ps1.
- `COMMANDS.md`: `curl -s localhost:9464/metrics | grep gen_ai` is now `curl.exe -s localhost:9464/metrics | Select-String gen_ai`. Windows PowerShell has no grep, and curl is an alias of Invoke-WebRequest.
- `COMMANDS.md`: corrected; the corrected file is in this folder. Windows PowerShell 5.1 has no VAR=value prefix; the variables are removed before the tests.
