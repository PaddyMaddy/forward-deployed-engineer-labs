# A Typed, Packaged Python Project with uv, mypy and Logging: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Create (what the video does from scratch)

```bash
uv init --package --build-backend hatchling paddymaddy-tickets
cd paddymaddy-tickets
uv add --dev mypy pytest ruff
```

## 2. Use these files

```bash
uv sync
uv run mypy src
uv run triage "VPN down for all users" --log-level INFO
uv run pytest -q
```
