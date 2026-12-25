# Changes to these exercise files

- `COMMANDS.md`: `export MCP_DEMO_TOKENS="demo-read-token=tickets:read;demo-write-token=tickets:read tickets:write"` is now `$env:MCP_DEMO_TOKENS="demo-read-token=tickets:read;demo-write-token=tickets:read tickets:write"`. Windows PowerShell 5.1 has no export.
- `COMMANDS.md`: `curl -i -X POST http://127.0.0.1:8000/mcp -d '{}'` is now `curl.exe -i -X POST http://127.0.0.1:8000/mcp -d '{}'`.
