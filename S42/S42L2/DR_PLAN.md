# Ask PaddyMaddy: disaster recovery plan (v1, PaddyMaddy FDE team)

| Item | Target | How we meet it |
|---|---|---|
| RTO (time to restore service) | 15 minutes | Restore script + runbook; drill every quarter (`python restore_drill.py`) |
| RPO (data we may lose) | 1 hour | Hourly backups; managed database point-in-time restore in production |
| Backup location | Separate account / subscription and region | Cloud: S3 with versioning + Object Lock, or an Azure Recovery Services vault |
| Verification | Every backup | SHA-256 manifest + `PRAGMA integrity_check` + row counts after restore |

## What is backed up
- `app.db` feedback store (this lab: SQLite; production: Amazon RDS for PostgreSQL / Azure Database for PostgreSQL)
- Vector index snapshots and the knowledge-base source files (rebuilding an index from source is slower than restoring it)
- Configuration and prompts (in Git; restore = redeploy a tag)

## Restore steps (the drill follows these)
1. Declare the incident, name an incident commander, freeze deployments.
2. Pick the newest backup whose checksum matches its manifest.
3. Restore to a new file / instance, never over the only copy.
4. Verify: integrity check, row counts, a smoke test of `/answer`.
5. Swap traffic to the restored copy; record the measured RTO and the data window lost (RPO).
6. Write the postmortem; fix what made the restore slow.

## Cloud equivalents (simulated in the demo)
- AWS: `aws backup start-restore-job ...`, or `aws rds restore-db-instance-to-point-in-time ...`
- Azure: `az postgres flexible-server restore --restore-time ...`, Azure Backup vault restore
