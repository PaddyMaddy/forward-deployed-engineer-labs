# Changes to these exercise files

- `COMMANDS.md`: `uv pip install -r requirements.txt` is now `pip install -r requirements.txt`.
- `COMMANDS.md`: `cp .env.example .env` is now `Copy-Item .env.example .env`.
- `COMMANDS.md`: `cd tests && pytest -q` is now `cd tests; pytest -q`. PowerShell 5.1 has no &&.
