# Changes to these exercise files

- `COMMANDS.md`: `echo $?` is now `echo $LASTEXITCODE`.
- `COMMANDS.md`: `cd backend && pytest -q` is now `cd backend; pytest -q`. && is not valid in Windows PowerShell 5.1.
- `COMMANDS.md`: `uv venv && source .venv/bin/activate` is now `uv venv; .venv\Scripts\activate`.
- `COMMANDS.md`: corrected; the corrected file is in this folder.
