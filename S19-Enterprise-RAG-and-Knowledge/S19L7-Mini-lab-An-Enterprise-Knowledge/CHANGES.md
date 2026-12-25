# Changes to these exercise files

- `COMMANDS.md`: `uv venv && source .venv/bin/activate` is now `python -m venv .venv; .\.venv\Scripts\Activate.ps1`. No uv; PowerShell 5.1.
- `COMMANDS.md`: `uv pip install -r requirements.txt` is now `pip install -r requirements.txt "tokenizers<0.22"`. No uv; FlashRank 0.2.10 fails with newer tokenizers.
- `requirements.txt`: `(no tokenizers pin)` is now `tokenizers<0.22`. FlashRank 0.2.10 fails with newer tokenizers.
- `COMMANDS.md`: now has `python chat.py --user paddy@paddymaddy.com "Who is on call for the system where I submit expense claims?"`.
- `COMMANDS.md`: now has `python chat.py --user paddy@paddymaddy.com "My laptop keyboard is down to half its keys, can I get a new laptop?"`.
- `COMMANDS.md`: corrected; the corrected file is in this folder.
- `COMMANDS.md`: now has `POST /reindex with X-User paddy@paddymaddy.com (Swagger UI, or curl.exe -X POST localhost:8000/reindex -H "X-User: paddy@paddymaddy.com")`.
