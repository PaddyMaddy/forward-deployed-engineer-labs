# A2A Agent Cards and Tasks Across Frameworks: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Server

```bash
python inventory_agent.py
curl.exe -s http://127.0.0.1:9999/.well-known/agent-card.json | python -m json.tool
```

## 2. Clients (second terminal)

```bash
python a2a_client.py
python maf_client.py
```

## 3. Google ADK (key needed)

```bash
pip install "google-adk[a2a]"
$env:GOOGLE_API_KEY="<your key>"
uvicorn adk_procurement_agent:a2a_app --port 8001
```

## 4. Test

```bash
pytest -q
```
