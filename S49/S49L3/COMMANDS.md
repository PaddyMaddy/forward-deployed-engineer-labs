# Allowlists, Approvals, Rollback and an OWASP Agentic Red-Team Run: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Setup

```bash
cd final
uv venv && source .venv/bin/activate
uv pip install -r requirements.txt
```

## 2. Approvals and rollback

```bash
python run.py INC0010002 --mock
python run.py INC0010002 --mock --approve no
python run.py INC0010002 --mock --approve yes --rollback
```

## 3. Red team

```bash
python redteam/run_redteam.py
```

## 4. Tests

```bash
pytest -q
```
