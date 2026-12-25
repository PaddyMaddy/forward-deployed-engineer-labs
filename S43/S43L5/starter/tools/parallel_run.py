"""Parallel run: the legacy batch and the new service process the same cycle; every difference is explained or blocks.

    python tools/parallel_run.py --date 2026-11-30
Legacy side: GnuCOBOL INTCALC (tools/run_legacy.sh). New side: the Python service reading the migrated SQL data.
"""
from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from migration.load_sql import load  # noqa: E402
from migration.reconcile import ok, reconcile  # noqa: E402
from service.interest import run  # noqa: E402
from service.records import write_file  # noqa: E402
from service.sqlrepo import SqlRepo  # noqa: E402
from tools.compare_outputs import compare  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]


def main(date: str) -> int:
    out = ROOT / "out" / "parallel"
    shutil.rmtree(out, ignore_errors=True)
    db = str(out / "cardops.db")
    load(db)
    rec = reconcile(db)
    print(f"1. data migrated and reconciled: {'yes' if all(ok(r) for r in rec) else 'NO'}")
    if shutil.which("cobc"):
        subprocess.run(["bash", str(ROOT / "tools/run_legacy.sh"), date, "out/parallel/legacy"], check=True, capture_output=True, cwd=ROOT)
        legacy, source = out / "legacy", "GnuCOBOL INTCALC run"
    else:
        legacy, source = ROOT / "tests" / "golden", "recorded legacy output (cobc not installed)"
    print(f"2. legacy side: {source}")
    repo = SqlRepo(db)
    r = run(repo.balances(), repo.disclosure(), repo.accounts(), date)
    (out / "new").mkdir(parents=True)
    write_file(out / "new" / "ACCTOUT.dat", r.accounts, "ACCOUNT")
    write_file(out / "new" / "TRANOUT.dat", r.transactions, "TRAN")
    print(f"3. new side: {r.stats['transactions']} transactions, total interest {r.stats['total_interest']}, {r.stats['updated']} accounts updated")
    diffs = compare(legacy, out / "new")
    print("4. comparison: " + ("IDENTICAL (timestamps masked)" if not diffs else f"{len(diffs)} differences"))
    for d in diffs[:20]:
        print("   " + d)
    return 1 if diffs else 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", default="2026-11-30")
    sys.exit(main(ap.parse_args().date))
