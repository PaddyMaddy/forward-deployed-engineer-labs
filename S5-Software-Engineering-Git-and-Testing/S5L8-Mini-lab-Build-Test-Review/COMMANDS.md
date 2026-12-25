# Build, Test, Review and Version a Production-Ready Service: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Build and test

```bash
uv sync
uv run pytest -q
uv run ruff check .
uv run ruff format --check .
```

## 2. Run

```bash
uv run uvicorn ticket_summary.main:app --app-dir src --port 8000
```

## 3. Release

```bash
git tag -a v1.1.0 -m "v1.1.0"
git push --tags
```
