# Changes to these exercise files

- `COMMANDS.md`: `uv venv && source .venv/bin/activate` is now `uv venv; .\.venv\Scripts\Activate.ps1`. Windows PowerShell 5.1 has no && or source; venv activation uses Scripts\Activate.ps1.
- `COMMANDS.md`: `OTEL_EXPORT=console python run_lab.py --port 9653` is now `$env:OTEL_EXPORT='console'; python run_lab.py --port 9653; Remove-Item Env:OTEL_EXPORT`. Windows PowerShell 5.1 has no VAR=value prefix (not shown in the video).
