# An Enterprise Knowledge Copilot with Citations: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Set up

```bash
python -m venv .venv; .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt "tokenizers<0.22"
```

## 2. Evaluate

```bash
python eval_copilot.py --no-window
python eval_copilot.py
```

## 3. Use

```bash
python chat.py --user paddy@paddymaddy.com "VPN shows error 809 at the hotel, what do I do?"
uvicorn api:app --port 8000
```

## 4. Test

```bash
pytest -q
```

## Corrections (use these instead)

These replace the matching commands above, for Windows PowerShell and for the current tool versions.

- Add this step: `python chat.py --user paddy@paddymaddy.com "Who is on call for the system where I submit expense claims?"`.
- Add this step: `python chat.py --user paddy@paddymaddy.com "My laptop keyboard is down to half its keys, can I get a new laptop?"`.
- Add this step: `curl.exe --% -s localhost:8000/ask -H "X-User: contractor@example.com" -H "content-type: application/json" -d "{\"question\": \"When is the general ledger locked at month end?\"}"`.
- Add this step: POST /reindex with X-User paddy@paddymaddy.com (Swagger UI, or curl.exe -X POST localhost:8000/reindex -H "X-User: paddy@paddymaddy.com").
