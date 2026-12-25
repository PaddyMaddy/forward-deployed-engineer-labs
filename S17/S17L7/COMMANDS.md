# An LLM Component with Validated Output, Tools and Fallback: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Setup

```bash
pip install -r requirements.txt
```

## 2. Offline demo and tests

```bash
python -m triage_component.demo
cd tests; pytest -q
```

## 3. Live API (needs keys and a ServiceNow instance or the mock)

```bash
uvicorn mock_servicenow:app --port 9420
uvicorn triage_component.api:app --port 8000
curl -s localhost:8000/triage -H 'Content-Type: application/json' -d '{"text":"VPN drops for the Denver office, INC0010002"}'
```
