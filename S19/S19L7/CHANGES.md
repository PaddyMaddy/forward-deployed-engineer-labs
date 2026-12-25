# Changes to these exercise files

- `COMMANDS.md`: `uv venv && source .venv/bin/activate` is now `python -m venv .venv; .\.venv\Scripts\Activate.ps1`. No uv; PowerShell 5.1.
- `COMMANDS.md`: `uv pip install -r requirements.txt` is now `pip install -r requirements.txt "tokenizers<0.22"`. No uv; FlashRank 0.2.10 fails with newer tokenizers.
- `requirements.txt`: `(no tokenizers pin)` is now `tokenizers<0.22`. FlashRank 0.2.10 fails with newer tokenizers.
- Sample email addresses of the team are replaced with example addresses.
