# Release and rollback runbook

| Situation | Action | Time to recover |
|---|---|---|
| Canary breaks the SLO (errors > 1% or p95 > 800 ms) | release.py rolls weights back to blue automatically | seconds |
| Problem found after a blue-green switch | `python release.py blue-green` set back to blue (one listener change); blue is still running | seconds |
| Bad schema change in EXPAND phase | `alembic downgrade -1` (expand steps are additive and reversible) | minutes |
| Need to undo a CONTRACT migration | Not instant: data in the dropped column is gone. That is why contract runs days later, after a backup | restore from backup |

Rules
1. Migrations run BEFORE the new code (expand), and the contract step ships in a LATER release.
2. Every migration has a tested downgrade; CI runs upgrade -> downgrade -> upgrade on a copy.
3. Never deploy a release that both changes the schema in a breaking way and depends on it.
