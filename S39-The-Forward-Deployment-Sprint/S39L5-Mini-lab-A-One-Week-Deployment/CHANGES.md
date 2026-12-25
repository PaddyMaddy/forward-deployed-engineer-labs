# Changes to these exercise files

- `COMMANDS.md`: `cd final/claimpilot-slice` is now `cd ../../final/claimpilot-slice`. COMMANDS.md runs part 2 right after part 1 (cd starter/claimpilot-slice) in the same terminal, so the relative path final/claimpilot-slice does not exist from there (PowerShell 5.1: Cannot find path).
- `README.md`: `$ cd starter/claimpilot-slice && pytest -q tests (and the three $ cd final/claimpilot-slice && ... lines under Expected output)` is now `$ cd starter/claimpilot-slice; pytest -q tests (same for the three final lines)`. Windows PowerShell 5.1 has no && (parser error: The token '&&' is not a valid statement separator); ';' works in PowerShell 5.1, PowerShell 7 and bash.
- `starter/claimpilot-slice/rules/engine.py, final/claimpilot-slice/rules/engine.py`: now has `"""engine.py: the ClaimPilot business rules (TDD business rules) as plain, testable Python.`.
- `starter/claimpilot-slice/docs/support_procedures_draft.md, final/claimpilot-slice/docs/support_procedures_draft.md`: now has `# Support procedures (draft from the deployment sprint; becomes the runbook later in the course)`.
- Sample email addresses of the team are replaced with example addresses.
- The sample SSN and phone number in the telemetry test are built from placeholder parts, so no real-looking number is stored in the file.
