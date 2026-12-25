# Dependency Injection, Middleware and Serving LLM Chains as APIs: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Run

```bash
fastapi dev app/main.py
```

## 2. Call it

```bash
curl -i -X POST http://127.0.0.1:8000/v1/summarize -H 'Content-Type: application/json' -H 'X-Request-ID: demo-001' -d '{"title":"VPN drops every 10 minutes","description":"Austin office, since the client update."}'
curl -N -X POST http://127.0.0.1:8000/v1/summarize/stream -H 'Content-Type: application/json' -d '{"title":"Laptop battery swelling"}'
curl -X POST http://127.0.0.1:8000/v1/summarize/batch -H 'Content-Type: application/json' -d '[{"title":"VPN drops every 10 minutes","description":"Austin office, since the client update."},{"title":"Laptop battery swelling"}]'
python -c "import json; print(json.dumps([{'title': 'VPN drops every 10 minutes'}] * 21))" > batch21.json
curl -i -X POST http://127.0.0.1:8000/v1/summarize/batch -H 'Content-Type: application/json' -d @batch21.json
```

## 3. Real model (optional)

```bash
pip install langchain-anthropic
export ANTHROPIC_API_KEY=...   # your key
LLM_PROVIDER=anthropic LLM_MODEL=<model id> fastapi dev app/main.py
```

## 4. Test

```bash
pytest -q
```
