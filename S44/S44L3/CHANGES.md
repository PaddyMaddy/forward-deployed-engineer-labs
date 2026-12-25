# Changes to these exercise files

- `COMMANDS.md`: `Run them from the top folder of these exercise files.` is now `Run them inside the final folder of these exercise files (in your own copy: the starter folder).`. Tools/, infra/ and tests/ exist only in final/ (and starter/), not in the exercise root.
- `COMMANDS.md`: `(no set-up section)` is now `## 0. Set up: cd final; uv venv (bash: && source .venv/bin/activate; Windows PowerShell: ; .venv\Scripts\activate); uv pip install -r requirements.txt`. Pytest -q (section 3) needs pyyaml from requirements.txt (tests/test_ci_and_container.py imports yaml); the exercise README describes the venv but COMMANDS.md did not.
- `COMMANDS.md`: corrected; the corrected file is in this folder. Main.parameters.json ships placeholder values (acrpaddymaddyeshop, an all-zero object ID) and main.bicep refers to an existing registry.
- `COMMANDS.md`: `pytest -q` is now `pytest -q (note: in Windows PowerShell 5.1 'cd final && pytest -q' is an error; run cd final, then pytest -q)`.
