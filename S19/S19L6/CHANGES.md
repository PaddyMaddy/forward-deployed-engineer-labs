# Changes to these exercise files

- `COMMANDS.md`: `uv venv && source .venv/bin/activate` is now `python -m venv .venv; .\.venv\Scripts\Activate.ps1`. No uv; PowerShell 5.1.
- `COMMANDS.md`: `uv pip install -r requirements.txt` is now `pip install -r requirements.txt "tokenizers<0.22"`. No uv; FlashRank 0.2.10 fails with newer tokenizers.
- `COMMANDS.md`: corrected; the corrected file is in this folder. Curl is Invoke-WebRequest in PS 5.1; quotes stripped.
- `COMMANDS.md`: `docker run -d --name pg -e POSTGRES_PASSWORD=<choose-one> -p 5432:5432 pgvector/pgvector:pg18` is now `docker run -d --name pg -e POSTGRES_PASSWORD=$env:PGPASSWORD -p 5432:5432 pgvector/pgvector:pg18`. Keep the password off screen.
- `COMMANDS.md`: `export DATABASE_URL=postgresql://postgres:<password>@localhost:5432/postgres` is now `$env:DATABASE_URL="postgresql://postgres@localhost:5432/postgres" (with $env:PGPASSWORD set)`. PowerShell; password off screen.
- `COMMANDS.md`: `psql "$DATABASE_URL" -f schema.sql` is now `psql $env:DATABASE_URL -f schema.sql`. PowerShell.
- `requirements.txt`: `(no tokenizers pin)` is now `tokenizers<0.22`. FlashRank 0.2.10 fails with newer tokenizers.
