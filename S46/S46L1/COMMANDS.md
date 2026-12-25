# MCP Servers for ServiceNow and SAP with Least-Privilege Accounts: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Set up

Windows PowerShell:

```powershell
cd final
uv venv; .venv\Scripts\activate
uv pip install -r requirements.txt
```

macOS / Linux:

```bash
cd final
uv venv && source .venv/bin/activate
uv pip install -r requirements.txt
```

## 2. In-process tour

```bash
python -m servers.try_servers
```

## 3. Over stdio (two terminals)

```bash
uvicorn mocks.mock_servicenow:app --port 9971
python -m servers.try_stdio
```

## 4. Mocks as servers (optional)

```bash
uvicorn mocks.mock_sap_odata:app --port 9972
uvicorn mocks.mock_soap_warranty:app --port 9973
```

## 5. Tests

```bash
pytest -q
```
