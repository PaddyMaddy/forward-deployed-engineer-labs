# A Multi-Agent Enterprise Assistant for Finance and Inventory: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Run

```bash
python run_assistant.py
python run_assistant.py --deny
python run_assistant.py "We need 3 standard laptops for interns (REQ-8121)."
```

## 2. Inspect and trace (optional)

```bash
npx @modelcontextprotocol/inspector python finance_mcp_server.py
$env:LANGSMITH_TRACING="true"; $env:LANGSMITH_API_KEY="<your key>"; $env:LANGSMITH_AGENT_ID="paddymaddy-assistant"; $env:LANGSMITH_AGENT_ENVIRONMENT="local"
python run_assistant.py
```

## 3. Test

```bash
pytest -q
```
