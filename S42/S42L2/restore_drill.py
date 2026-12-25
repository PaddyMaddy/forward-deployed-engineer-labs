"""Disaster-recovery drill: back up, keep writing, lose the database, restore, verify, and measure RTO and RPO.

    python restore_drill.py            # runs the whole drill in ./drill/
Targets come from DR_PLAN.md: RTO 15 minutes, RPO 1 hour (hourly backups).
"""
from __future__ import annotations

import json
import shutil
import sqlite3
import time
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path

from backup import backup, sha256, table_counts
from make_db import make

RTO_TARGET_S, RPO_TARGET_S = 15 * 60, 60 * 60


def latest_backup(folder: Path) -> tuple[Path, dict]:
    m = sorted(folder.glob("*.json"))[-1]
    return folder / json.loads(m.read_text())["file"], json.loads(m.read_text())


def healthy(db: Path) -> bool:
    try:
        with closing(sqlite3.connect(db)) as con:                      # closed even on a damaged file (Windows locks open files)
            return con.execute("PRAGMA integrity_check").fetchone()[0] == "ok" and table_counts(con).get("feedback", 0) > 0
    except sqlite3.DatabaseError:
        return False


def drill(work: Path) -> dict:
    if work.exists():
        shutil.rmtree(work)
    work.mkdir(parents=True)
    db, backups = work / "app.db", work / "backups"
    make(str(db))
    with closing(sqlite3.connect(db)) as con:
        print(f"1. primary database ready: {table_counts(con)}")
    b = backup(db, backups)
    print(f"2. scheduled backup taken: {b.name}")
    con = sqlite3.connect(db)
    con.executemany("INSERT INTO feedback (answer_id, rating, comment, created_utc) VALUES (?, 5, 'after backup', ?)",
                    [(f"ANS-NEW-{i}", datetime.now(timezone.utc).isoformat()) for i in range(7)])
    con.commit(); con.close()
    print("3. service keeps writing: 7 new feedback rows after the backup")
    db.write_bytes(db.read_bytes()[:4096] + b"\x00" * 2048)           # the disaster: a damaged file
    print(f"4. DISASTER: database file damaged -> healthy={healthy(db)}")
    t0 = time.perf_counter()
    src, manifest = latest_backup(backups)
    assert sha256(src) == manifest["sha256"], "backup checksum does not match its manifest"
    shutil.copyfile(src, work / "app.restoring.db")
    (work / "app.restoring.db").replace(db)                             # atomic swap into place
    with closing(sqlite3.connect(db)) as con:
        restored = table_counts(con)
    ok = healthy(db) and restored == manifest["tables"]
    rto = time.perf_counter() - t0
    rpo = (datetime.now(timezone.utc) - datetime.fromisoformat(manifest["created_utc"])).total_seconds()
    print(f"5. restored {src.name}: checksum ok, integrity ok={ok}, rows={restored}")
    result = {"restored_ok": ok, "rows_lost": 7, "rto_seconds": round(rto, 3), "rpo_seconds_this_drill": round(rpo, 1),
              "rto_target_seconds": RTO_TARGET_S, "rpo_target_seconds": RPO_TARGET_S,
              "meets_targets": ok and rto < RTO_TARGET_S and rpo < RPO_TARGET_S}
    print(f"6. RTO {result['rto_seconds']} s (target {RTO_TARGET_S} s); data written after the backup was lost: "
          f"{result['rows_lost']} rows (RPO target: at most {RPO_TARGET_S // 60} min of data)")
    print(f"DRILL {'PASSED' if result['meets_targets'] else 'FAILED'}")
    return result


if __name__ == "__main__":
    drill(Path("drill"))
