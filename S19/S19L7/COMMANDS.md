# An Enterprise Knowledge Copilot with Citations: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.


**Also run:**

```
python chat.py --user paddy@paddymaddy.com "Who is on call for the system where I submit expense claims?"
```


**Also run:**

```
python chat.py --user paddy@paddymaddy.com "My laptop keyboard is down to half its keys, can I get a new laptop?"
```


**Also run:**

```
curl.exe --% -s localhost:8000/ask -H "X-User: contractor@example.com" -H "content-type: application/json" -d "{\"question\": \"When is the general ledger locked at month end?\"}"
```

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
