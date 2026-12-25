# Changes to these exercise files

- `COMMANDS.md`: `curl -s http://127.0.0.1:9999/.well-known/agent-card.json` is now `curl.exe -s http://127.0.0.1:9999/.well-known/agent-card.json | python -m json.tool`. Curl is an alias in PowerShell 5.1; output indented as in the README.
- `COMMANDS.md`: `export GOOGLE_API_KEY=<your key>` is now `$env:GOOGLE_API_KEY="<your key>"`. PowerShell 5.1.
- `requirements.txt`: `agent-framework-core>=1.26` is now `agent-framework-core==1.26.0`.
