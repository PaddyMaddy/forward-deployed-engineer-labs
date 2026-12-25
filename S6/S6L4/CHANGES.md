# Changes to these exercise files

- `COMMANDS.md`: `echo '{"tool_name":"Bash","tool_input":{"command":"git push --force origin main"}}' | python .claude/hooks/block_dangerous.py; echo exit=$?` is now `'{"tool_name":"Bash","tool_input":{"command":"git push --force origin main"}}' | python .claude/hooks/block_dangerous.py; "exit=$LASTEXITCODE"`. Windows PowerShell has no $? exit code for echo=$?; use $LASTEXITCODE (Windows version of the command).
- `COMMANDS.md`: `codex` is now `codex --no-daemon`.
