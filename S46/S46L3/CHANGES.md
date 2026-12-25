# Changes to these exercise files

- `COMMANDS.md`: `ALLOW_WRITES=true python -m agent.approve_cli "Acme Retail (sample) says order 5001 has not shipped. Why, and is there a ticket?"` is now `$env:ALLOW_WRITES="true"  then  python -m agent.approve_cli "Acme Retail (sample) says order 5001 has not shipped. Why, and is there a ticket?" --yes`.
- `COMMANDS.md`: now has `python -m agent.approve_cli "Add a note to INC0010002 that the network vendor has been contacted" --no`.
- `COMMANDS.md`: `SAP_WRITE_MODE=live python -m agent.approve_cli "Order 5001: please unblock it" --yes` is now `$env:SAP_WRITE_MODE="live"  then  python -m agent.approve_cli "Order 5001: please unblock it" --yes  (and Remove-Item Env:SAP_WRITE_MODE afterwards)`. The bash prefix VAR=value is not valid in Windows PowerShell.
- `COMMANDS.md`: `Run them from the top folder of these exercise files.` is now `Run them from the project folder (the final folder, where agent, servers and tests are).`. The agent package is inside final; from the exercise top folder python -m agent.approve_cli fails with No module named agent (demo_spec step 10 itself says cd final).
- `COMMANDS.md`: `## 2. Audit ... ## 3. Live mode (order: audit verify, then live mode)` is now `a note: run audit verify before live mode (expected OK: 8 entries, chain intact)`.
