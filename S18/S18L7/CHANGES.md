# Changes to these exercise files

- `COMMANDS.md`: `uv pip install torch --index-url https://download.pytorch.org/whl/cpu` is now `pip install torch --index-url https://download.pytorch.org/whl/cpu`. Uv is not installed; plain pip works in the virtual environment.
- `COMMANDS.md`: `uv pip install -r requirements.txt` is now `pip install -r requirements.txt`. Uv is not installed; plain pip works in the virtual environment.
- `COMMANDS.md`: `cd tests && pytest -q` is now `cd tests; pytest -q`. && is not valid in Windows PowerShell 5.1.
