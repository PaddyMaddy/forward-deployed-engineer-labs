# A Lab Health Check Script for Every Tool, Account and Key: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Set up

```bash
uv venv
.venv\Scripts\activate
uv pip install -r requirements.txt
cp .env.example .env
```

## 2. Run

```bash
python lab_health.py
python lab_health.py --live
pytest -q
```
