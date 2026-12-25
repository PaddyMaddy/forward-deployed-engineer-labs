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
python chat.py --user lead-engineer@example.com "VPN shows error 809 at the hotel, what do I do?"
uvicorn api:app --port 8000
```

## 4. Test

```bash
pytest -q
```
