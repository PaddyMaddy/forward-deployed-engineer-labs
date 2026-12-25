# Changes to these exercise files

- `COMMANDS.md`: `uv pip install torch --index-url https://download.pytorch.org/whl/cpu` is now `pip install torch --index-url https://download.pytorch.org/whl/cpu`.
- `COMMANDS.md`: `uv pip install -r requirements.txt` is now `pip install -r requirements.txt`.
- `COMMANDS.md`: `cd tests && pytest -q` is now `cd tests; pytest -q`. Windows PowerShell 5.1 does not accept &&.
