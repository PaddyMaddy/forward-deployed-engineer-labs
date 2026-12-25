# An A2A Hand-Off to an Agent on Another Framework: Commands

Every command shown in the video, in the video's order. Run them from the project folder (`final` in these exercise files): it holds agents, change_agent, mcp_servers, servicenow and run.py.
Windows PowerShell first; the bash form (macOS / Linux) follows each block.

## 1. Setup

```powershell
cd final
uv venv; .venv\Scripts\activate
uv pip install -r requirements.txt
```

```bash
cd final
uv venv && source .venv/bin/activate
uv pip install -r requirements.txt
```

## 2. Three terminals (each in the project folder, with the venv active)

Terminal 1, the mock ServiceNow with change requests (it needs no address of its own):

```powershell
uvicorn servicenow.mock_ext:app --port 9081
```

Terminal 2, the change agent, pointed at that mock:

```powershell
$env:SN_BASE_URL="http://127.0.0.1:9081"
uvicorn change_agent.server:app --port 9101
```

Terminal 3, read the agent card, then run the team against both services:

```powershell
curl.exe -s http://127.0.0.1:9101/.well-known/agent-card.json
$env:SN_BASE_URL="http://127.0.0.1:9081"
$env:CHANGE_AGENT_URL="http://127.0.0.1:9101/"
python run.py INC0010002
```

In Windows PowerShell 5.1, plain `curl` is a shortcut for Invoke-WebRequest and does not accept `-s`: type `curl.exe`.

```bash
uvicorn servicenow.mock_ext:app --port 9081
SN_BASE_URL=http://127.0.0.1:9081 uvicorn change_agent.server:app --port 9101
curl -s http://127.0.0.1:9101/.well-known/agent-card.json
SN_BASE_URL=http://127.0.0.1:9081 CHANGE_AGENT_URL=http://127.0.0.1:9101/ python run.py INC0010002
```

## 3. Tests

```powershell
pytest -q
```

(bash: the same line.)

## Optional: one terminal, nothing else to start

```powershell
python run.py INC0010002 --mock
```

(bash: the same line. Not shown in the video.)
