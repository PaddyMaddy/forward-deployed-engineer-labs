# A Lab Health Check Script for Every Tool, Account and Key: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Set up

```bash
uv venv && source .venv/bin/activate
uv pip install -r requirements.txt
cp .env.example .env
```

## 2. Run

```bash
python lab_health.py
python lab_health.py --live
pytest -q
```

## Corrections (use these instead)

These replace the matching commands above, for Windows PowerShell and for the current tool versions.

- Instead of `uv venv && source .venv/bin/activate`: uv venv
.venv\Scripts\activate. The line is for macOS/Linux shells; in Windows PowerShell 5.1 '&&' and 'source' fail.
