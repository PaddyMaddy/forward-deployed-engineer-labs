# Changes to these exercise files

- `COMMANDS.md`: `Run them from the top folder of these exercise files.` is now `Run them inside the final folder of these exercise files (in your own copy: the starter folder).`. Assistant/, tests/ and requirements.txt exist only in final/ (and starter/), not in the exercise root.
- `COMMANDS.md`: corrected; the corrected file is in this folder. Try_sso, evals and pytest need fastapi, httpx, pyjwt[crypto] and pyyaml from requirements.txt; the exercise README describes the venv but COMMANDS.md did not.
- `COMMANDS.md`: `uvicorn assistant.app:app --port 9944` is now `uv pip install uvicorn, then uvicorn assistant.app:app --port 9944`. Requirements.txt has fastapi but not uvicorn, so the command is not found after the documented install.
- `COMMANDS.md`: corrected; the corrected file is in this folder. The line was prose inside a bash block, not a command.
- `COMMANDS.md`: `pytest -q` is now `pytest -q (note: in Windows PowerShell 5.1 'cd final && pytest -q' is an error; run cd final, then pytest -q)`. Command unchanged; note for Windows PowerShell 5.1 users ('&&' parser error).
