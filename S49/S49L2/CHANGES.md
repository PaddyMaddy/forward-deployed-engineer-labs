# Changes to these exercise files

- `COMMANDS.md`: `SN_BASE_URL=http://127.0.0.1:9081 uvicorn servicenow.mock_ext:app --port 9081` is now `uvicorn servicenow.mock_ext:app --port 9081`.
- `COMMANDS.md`: `SN_BASE_URL=http://127.0.0.1:9081 uvicorn change_agent.server:app --port 9101` is now `$env:SN_BASE_URL="http://127.0.0.1:9081" (Enter), then uvicorn change_agent.server:app --port 9101`.
- `COMMANDS.md`: `curl -s http://127.0.0.1:9101/.well-known/agent-card.json` is now `curl.exe -s http://127.0.0.1:9101/.well-known/agent-card.json`.
- `COMMANDS.md`: `SN_BASE_URL=http://127.0.0.1:9081 CHANGE_AGENT_URL=http://127.0.0.1:9101/ python run.py INC0010002` is now `$env:SN_BASE_URL="http://127.0.0.1:9081"; $env:CHANGE_AGENT_URL="http://127.0.0.1:9101/"; python run.py INC0010002 (three lines in terminal 3)`.
- `COMMANDS.md`: `uv venv && source .venv/bin/activate` is now `uv venv; .venv\Scripts\activate`.
- `COMMANDS.md`: `Run them from the top folder of these exercise files. / ## 3. One terminal: python run.py INC0010002 --mock` is now `Run them from the project folder (final). The --mock run moves to an optional section after the tests.`.
