"""Legacy path for the router: ask the legacy INTCALC program for one account's interest.

On the mainframe this would be a call through an API layer in front of the batch/CICS programs. In the lab we run the
GnuCOBOL build of INTCALC on a one-account extract (needs cobc). Without GnuCOBOL we replay the recorded legacy output
(tests/golden/TRANOUT.dat) and say so in the response (source = "recorded").
"""
from __future__ import annotations

import os
import shutil
import subprocess
import tempfile
from pathlib import Path

from service.records import read_file, write_file

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "build" / "INTCALC"


def _compile() -> bool:
    if BUILD.exists():
        return True
    if not shutil.which("cobc"):
        return False
    BUILD.parent.mkdir(exist_ok=True)
    subprocess.run(["cobc", "-x", "-fsign=EBCDIC", "-I", str(ROOT / "legacy/cpy"), "-o", str(BUILD), str(ROOT / "legacy/cbl/INTCALC.cbl")], check=True)
    return True


def preview(acct_id: int, run_date: str = "2026-11-30", data: Path = ROOT / "legacy" / "data") -> dict:
    if not _compile():
        trans = [t for t in read_file(ROOT / "tests/golden/TRANOUT.dat", "TRAN") if t["acct_id"] == acct_id]
        return {"acct_id": acct_id, "amounts": [f"{t['amt']:.2f}" for t in trans], "total_interest": f"{sum(t['amt'] for t in trans):.2f}", "source": "recorded"}
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        write_file(t / "TCATBAL.dat", [r for r in read_file(data / "TCATBAL.dat", "TCATBAL") if r["acct_id"] == acct_id], "TCATBAL")
        write_file(t / "ACCTDATA.dat", [r for r in read_file(data / "ACCTDATA.dat", "ACCOUNT") if r["acct_id"] == acct_id], "ACCOUNT")
        env = dict(os.environ, DD_TCATBAL=str(t / "TCATBAL.dat"), DD_DISCGRP=str(data / "DISCGRP.dat"), DD_ACCTIN=str(t / "ACCTDATA.dat"),
                   DD_ACCTOUT=str(t / "ACCTOUT.dat"), DD_TRANOUT=str(t / "TRANOUT.dat"))
        subprocess.run([str(BUILD), run_date], env=env, check=True, capture_output=True)
        trans = read_file(t / "TRANOUT.dat", "TRAN")
    return {"acct_id": acct_id, "amounts": [f"{x['amt']:.2f}" for x in trans], "total_interest": f"{sum(x['amt'] for x in trans):.2f}", "source": "legacy INTCALC"}
