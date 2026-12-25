# AGENTS.md Memory, MCP Tools and Reusable Skills: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match AGENTS.md, MCP, Claude Code skills/subagents/hooks as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Give a coding agent lasting project knowledge, tools through MCP, reusable skills and subagents, and hard safety limits with hooks.

## What's inside
| Folder / file | What it is |
|---|---|
| `AGENTS.md / CLAUDE.md` | Project memory for every agent; CLAUDE.md imports AGENTS.md |
| `mcp_server/` | The tickets MCP server |
| `data/` | Sample tickets (fictional) |
| `.mcp.json / .codex/` | The MCP server registered for Claude Code and Codex |
| `.claude/` | Settings, hooks, the release-notes skill and two subagents |
| `triage/` | The triage library |
| `tests/` | Tests for rules, MCP server, hooks and skill |
| `requirements.txt` | Packages |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "Running Coding Agents in Terminal, IDE, Cloud and GitHub"

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).

## Steps (same order as the video)
1. Read AGENTS.md and CLAUDE.md.
2. Run the MCP server tests, then open the server in the MCP Inspector.
3. Open the project in Claude Code, approve the tickets server and ask about P1 tickets.
4. Ask the same in Codex.
5. Run the release-notes skill.
6. Try the hooks by hand, then ask the agent to edit .env.
7. Run all tests.

## Expected output
```
$ echo '{"tool_name":"Bash","tool_input":{"command":"git push --force origin main"}}' | python .claude/hooks/block_dangerous.py; echo exit=$?
Blocked by project hook: force push. Ask the human to run it if it is really needed.
exit=2

$ pytest -q
......................                                                   [100%]
22 passed in 1.78s
```

## Troubleshooting
- `/mcp` shows the server as pending approval -> Start `claude` interactively in the project folder and approve it, or run `claude mcp reset-project-choices`
- ModuleNotFoundError: mcp.server.fastmcp -> You have MCP SDK 2.x: FastMCP is now MCPServer (`from mcp.server.mcpserver import MCPServer`)
- The hook never runs -> Hooks in .claude/settings.json load at session start: restart the session; check `/hooks`

## Try it yourself
- Add a `reassign_ticket` tool and mark it destructive; what should the permission rule be?
- Add a Stop hook that runs `pytest -q` and blocks finishing while tests fail.

## What this lab covers
Give a coding agent lasting project knowledge, tools through MCP, reusable skills and subagents, and hard safety limits with hooks.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Install and test
2. Try the MCP server
3. Try a hook by hand
4. Release notes without an agent
5. Corrections (use these instead)

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- A step that needs an account, a paid resource, a live service or other people that are not part of the exercise files

See `CHANGES.md` for what was corrected compared with the first version of these files.
