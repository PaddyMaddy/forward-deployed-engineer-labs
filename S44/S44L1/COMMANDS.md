# Assessing eShop and Upgrading with GitHub Copilot Modernization: Commands

Every command shown in the video, in order. Run them inside the `final` folder of these exercise files.

## 1. Set up

macOS / Linux (bash):

```bash
cd final
uv venv && source .venv/bin/activate
uv pip install -r requirements.txt
```

Windows (PowerShell):

```powershell
cd final
uv venv; .venv\Scripts\activate
uv pip install -r requirements.txt
```

## 2. Assess

```bash
python tools/get_eshop.py
python tools/assess_eshop.py vendor/eshop --out docs/02-assessment.md
python tools/assess_eshop.py vendor/eshop --offline data/advisories-2026-11-30.json
```

Notes:
- The live assessment asks the GitHub Advisory Database once per package (42 requests); `get_eshop.py` makes one more.
  Without a sign-in GitHub allows 60 requests an hour for your network, so you can run the live check about once an hour.
  On HTTP 403, wait for the hour to pass or use the `--offline` line.
- The `--offline` line writes `docs/02-assessment.md` too (the default `--out`), from the saved records of 2026-11-30.
- On Windows the report is written with Windows line endings; the text is the same.

## 3. Tests

```bash
pytest -q
```

(Still inside `final`. In Windows PowerShell 5.1 `cd final && pytest -q` is an error: run `cd final`, then `pytest -q`.)
