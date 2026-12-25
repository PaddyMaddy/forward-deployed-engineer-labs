# An MCP Server in Front of an Enterprise System: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Start the mocks

```bash
python run_mocks.py
```

## 2. Start the MCP server over HTTP

```bash
python enterprise_mcp.py --http --port 8000
```

## 3. Call it

```bash
python mcp_client_demo.py http://127.0.0.1:8000/mcp
```

## 4. Over stdio (what AI hosts use)

```bash
python enterprise_mcp.py
```

## 5. Tests

```bash
pytest -q
```
