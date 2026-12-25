# Storing LLM Keys Safely and Capping API Spend: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Set up

```bash
uv venv
.venv\Scripts\activate
uv pip install -r requirements.txt
cp .env.example .env
```

## 2. Check git ignores the keys

```bash
git init
git check-ignore -v .env
```

## 3. Run

```bash
python settings.py
python spend_guard.py
pytest -q
```
