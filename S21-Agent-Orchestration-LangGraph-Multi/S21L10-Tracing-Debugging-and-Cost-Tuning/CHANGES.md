# Changes to these exercise files

- `COMMANDS.md`: `export LANGSMITH_TRACING=true LANGSMITH_ENDPOINT=http://127.0.0.1:8085 LANGSMITH_API_KEY=local-practice LANGSMITH_DISABLE_RUN_COMPRESSION=true` is now `$env:LANGSMITH_TRACING="true"; $env:LANGSMITH_ENDPOINT="http://127.0.0.1:8085"; $env:LANGSMITH_API_KEY="local-practice"; $env:LANGSMITH_DISABLE_RUN_COMPRESSION="true"`. PowerShell 5.1.
- `COMMANDS.md`: `export LANGSMITH_TRACING=true LANGSMITH_API_KEY=<your key> LANGSMITH_AGENT_ID=paddymaddy-refunds LANGSMITH_AGENT_ENVIRONMENT=local` is now `$env:LANGSMITH_TRACING="true"; $env:LANGSMITH_API_KEY="<your key>"; $env:LANGSMITH_AGENT_ID="paddymaddy-refunds"; $env:LANGSMITH_AGENT_ENVIRONMENT="local"`.
