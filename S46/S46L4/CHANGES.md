# Changes to these exercise files

- `COMMANDS.md`: `ALLOW_WRITES=true python -m agent.show_trace "Acme Retail (sample) says order 5001 has not shipped. Why, and is there a ticket?" --approve Maddy` is now `$env:ALLOW_WRITES="true"; python -m agent.show_trace "Acme Retail (sample) says order 5001 has not shipped. Why, and is there a ticket?" --approve Maddy`.
- `COMMANDS.md`: `export LANGFUSE_PUBLIC_KEY=... LANGFUSE_SECRET_KEY=... LANGFUSE_BASE_URL=https://cloud.langfuse.com` is now `$env:LANGFUSE_PUBLIC_KEY="..."; $env:LANGFUSE_SECRET_KEY="..."; $env:LANGFUSE_BASE_URL="https://cloud.langfuse.com"`.
