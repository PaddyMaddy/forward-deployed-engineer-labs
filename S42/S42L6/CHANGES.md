# Changes to these exercise files

- `tests/test_incident.py`: `sandbox fixture copies the live releases.json as it is (shutil.copy) and test_rollback_switches_and_audits asserts the audit 'from' == 'v43'` is now `sandbox fixture sets the copy's "current" back to "v43" before the test (json load, reg["current"] = "v43", write back)`.
- `COMMANDS.md`: now has `python rollback.py --to v43 --by Paddy --reason "gate check"`.
- `COMMANDS.md`: corrected; the corrected file is in this folder.
