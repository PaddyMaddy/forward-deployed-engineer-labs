# Changes to these exercise files

- `COMMANDS.md`: `uv venv && source .venv/bin/activate` is now `python -m venv .venv; .\.venv\Scripts\Activate.ps1`. Uv is not installed; PowerShell 5.1.
- `COMMANDS.md`: `uv pip install -r requirements.txt` is now `pip install -r requirements.txt "tokenizers<0.22"`. Uv is not installed; FlashRank 0.2.10 fails with newer tokenizers.
- `COMMANDS.md`: `docker run -d --name neo4j -p 7474:7474 -p 7687:7687 -e NEO4J_AUTH=neo4j/<choose-a-password> neo4j:2026.10` is now `docker run -d --name neo4j -p 7474:7474 -p 7687:7687 -e NEO4J_AUTH="neo4j/$env:NEO4J_PASSWORD" neo4j:2026.10`. Keep the password off screen.
- `COMMANDS.md`: `export NEO4J_URI=neo4j://localhost:7687 NEO4J_USER=neo4j NEO4J_PASSWORD=<your password>` is now `$env:NEO4J_URI="neo4j://localhost:7687"; $env:NEO4J_USER="neo4j"; $env:NEO4J_PASSWORD="<your password>"`. PowerShell.
- `requirements.txt`: `(no tokenizers pin)` is now `tokenizers<0.22`. FlashRank 0.2.10 fails with newer tokenizers.
