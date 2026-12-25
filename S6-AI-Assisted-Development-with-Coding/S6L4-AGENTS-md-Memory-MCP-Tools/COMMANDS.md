# AGENTS.md Memory, MCP Tools and Reusable Skills: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Install and test

```bash
uv pip install -r requirements.txt
pytest -q
ruff check .
```

## 2. Try the MCP server

```bash
npx @modelcontextprotocol/inspector python mcp_server/tickets_server.py
claude mcp add --transport stdio --scope project tickets -- python mcp_server/tickets_server.py   # writes .mcp.json (already included)
codex --no-daemon mcp list
```

## 3. Try a hook by hand

```bash
'{"tool_name":"Bash","tool_input":{"command":"git push --force origin main"}}' | python .claude/hooks/block_dangerous.py; "exit=$LASTEXITCODE"
```

## 4. Release notes without an agent

```bash
python .claude/skills/release-notes/scripts/release_notes.py --version v0.2.0
```
