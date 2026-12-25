# A Supervisor Agent Team with ServiceNow via MCP and Runbook RAG: Commands

Every command shown in the video, in the video's order. Run them from the project folder (`final` in these exercise files): it holds agents, mcp_servers, servicenow and run.py.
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

## 2. Run as separate services (one terminal each)

```powershell
uvicorn servicenow.mock_servicenow:app --port 8081
python -m mcp_servers.servicenow_mcp --http --port 9100
npx @modelcontextprotocol/inspector
```

(bash: the same three lines.) In the MCP Inspector (current UI), on the Servers list choose Add Servers > Add manually, enter a server ID (for example `servicenow`), set Transport to `streamable-http`, enter the URL `http://127.0.0.1:9100/mcp`, click Add, then switch the server's toggle to Connect. Open the Tools tab (five tools are listed), pick `get_incident`, enter `INC0010002` in the number field and click Execute Tool.

## 3. Run the team against the in-process mock

```powershell
python run.py INC0010002 --mock
python run.py INC0010001 --mock
python run.py INC0010003 --mock
```

(bash: the same three lines.)

Optional, against the mock on port 8081 started in part 2 (or your PDI: set the address and the account first):

```powershell
$env:SN_BASE_URL = "http://127.0.0.1:8081"
python run.py INC0010002
```

```bash
SN_BASE_URL=http://127.0.0.1:8081 python run.py INC0010002
```

## 4. Tests

```powershell
pytest -q
```

(bash: the same line.)
