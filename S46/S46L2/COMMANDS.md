# A LangGraph Agent That Answers and Acts Across Systems: Commands

Every command shown in the video, in order. Run them inside the `final` folder of these exercise files (that is where the `agent` package is). The video uses Windows PowerShell; the macOS / Linux (bash) form follows each PowerShell line where it differs.

## 1. Ask

```powershell
$env:ALLOW_WRITES="true"
python -m agent.graph "Acme Retail (sample) says order 5001 has not shipped. Why, and is there a ticket?"
Remove-Item Env:ALLOW_WRITES
python -m agent.graph "Acme Retail (sample) says order 5001 has not shipped. Why, and is there a ticket?"
python -m agent.graph "Is the scanner SN-ACME-0042 still under warranty?"
python -m agent.graph "Show the orders for customer 1000456"
python -m agent.graph "Any incidents about VPN?"
python -m agent.graph "Delete incident INC0010001"
python -m agent.graph "Are there open VPN incidents?"
```
bash: `ALLOW_WRITES=true python -m agent.graph "..."`, then the same question without the prefix.

## 2. Watch the graph, then hit the rate limit

The few lines of Python are in `watch_agent.py` (in `final`):

```powershell
python watch_agent.py
```

## 3. Over stdio

```powershell
$env:AGENT_MCP="stdio"
$env:ALLOW_WRITES="true"
python -m agent.graph "Acme Retail (sample) says order 5001 has not shipped. Why, and is there a ticket?"
```
Without the local stand-ins the first two tool calls fail. Start them, one terminal each, in `final`:

```powershell
uvicorn mocks.mock_servicenow:app --port 9971
uvicorn mocks.mock_sap_odata:app --port 9972
uvicorn mocks.mock_soap_warranty:app --port 9973
```
Then ask the order question again in the first terminal. Afterwards: `Remove-Item Env:AGENT_MCP` (bash: `unset AGENT_MCP`).

## 4. Tests

```powershell
pytest -q
```
