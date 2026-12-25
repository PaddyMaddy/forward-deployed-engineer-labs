# Changes to these exercise files

- `COMMANDS.md`: `uvicorn api.main:app --port 8000` is now `pwsh: .\.venv\Scripts\Activate.ps1; uvicorn api.main:app --port 8000`. On Windows the venv is not activated in a new terminal, so uvicorn is not found until the virtual environment is activated (.venv\Scripts\Activate.ps1).
