# Building and Securing an MCP Server with Approvals: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. In process and stdio

```bash
python client_demo.py
python client_demo.py --stdio
```

## 2. HTTP with bearer tokens (two terminals)

```bash
$env:MCP_DEMO_TOKENS="demo-read-token=tickets:read;demo-write-token=tickets:read tickets:write"
python tickets_server.py --http 8000
python client_demo.py --http 8000
curl.exe -i -X POST http://127.0.0.1:8000/mcp -d '{}'
```

## 3. MCP Inspector

```bash
npx @modelcontextprotocol/inspector python tickets_server.py
```

## 4. Test

```bash
pytest -q
```
