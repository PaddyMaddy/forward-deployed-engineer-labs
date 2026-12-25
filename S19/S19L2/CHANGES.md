# Changes to these exercise files

- `COMMANDS.md`: `uv venv && source .venv/bin/activate` is now `python -m venv .venv; .\.venv\Scripts\Activate.ps1`. Uv is not installed; FlashRank 0.2.10 fails with newer tokenizers (no enable_truncation).
- `COMMANDS.md`: `uv pip install -r requirements.txt` is now `pip install -r requirements.txt "tokenizers<0.22"`. Uv is not installed; FlashRank 0.2.10 fails with newer tokenizers (no enable_truncation).
