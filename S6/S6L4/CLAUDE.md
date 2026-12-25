@AGENTS.md

## Claude Code only
- Use plan mode for changes that touch more than two files.
- Delegate test writing to the `test-writer` subagent and ask the `reviewer` subagent for a review before you finish.
- The `tickets` MCP server is read only: use it to look up real examples before you change triage rules.
