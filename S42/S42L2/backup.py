"""Back up a live SQLite database with the online backup API and write a checksum manifest next to it.

    python backup.py app.db backups/
The same idea as a managed backup (Amazon RDS / Azure SQL point-in-time restore, AWS Backup, Azure Backup):
a consistent copy, stored apart from the primary, with something you can verify it against.
"""
from __future__ import annotations

import hashlib
import json
import sqlite3
import sys
from datetime import datetime, timezone
from pathlib import Path


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def table_counts(con: sqlite3.Connection) -> dict[str, int]:
    names = [r[0] for r in con.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")]
    return {n: con.execute(f'SELECT COUNT(*) FROM "{n}"').fetchone()[0] for n in names}


def backup(db: Path, outdir: Path) -> Path:
    outdir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc)
    target = outdir / f"{db.stem}-{stamp:%Y%m%dT%H%M%S%fZ}.db"
    src = sqlite3.connect(db)
    dst = sqlite3.connect(target)
    with dst:
        src.backup(dst)                      # consistent even while the service writes
    counts = table_counts(dst)
    src.close(); dst.close()
    manifest = {"file": target.name, "sha256": sha256(target), "tables": counts, "created_utc": stamp.isoformat()}
    target.with_suffix(".json").write_text(json.dumps(manifest, indent=1), encoding="utf-8")
    return target


if __name__ == "__main__":
    t = backup(Path(sys.argv[1]), Path(sys.argv[2] if len(sys.argv) > 2 else "backups"))
    print(f"backup written: {t.name}  manifest: {t.with_suffix('.json').name}")
