# Changes to these exercise files

- `COMMANDS.md`: `export DATABASE_URL=postgresql://... then python portal_demo.py` is now `uv pip install "psycopg[binary]>=3.3"; $env:DATABASE_URL='<same URL>'; python portal_demo.py`. Psycopg is commented out in requirements.txt, and PowerShell sets variables with $env:.
- Sample database passwords are replaced by `<choose-a-local-password>`; choose your own before running.
