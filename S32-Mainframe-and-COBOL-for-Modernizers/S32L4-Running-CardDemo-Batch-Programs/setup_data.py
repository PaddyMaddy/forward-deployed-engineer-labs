"""Prepare the CardDemo data like the setup jobs on z/OS do (ACCTFILE, XREFFILE, TCATBALF, DISCGRP jobs: IDCAMS
DEFINE CLUSTER + REPRO): load the ASCII extracts into indexed files and make the daily transaction file fixed-length.

    python setup_data.py           # -> work/
"""
from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path

D = Path("carddemo/app/data/ASCII")
W = Path("work")


def load(kind: str, src: str | None, dd: str, target: str) -> str:
    env = {**os.environ, f"DD_{dd}": str(W / target)}
    if src:
        env["DD_INFILE"] = str(D / src)
    return subprocess.run(["bin/LOADKSDS", kind], env=env, capture_output=True, text=True, check=True).stdout.strip()


def main() -> None:
    shutil.rmtree(W, ignore_errors=True)
    W.mkdir()
    print(load("ACCT", "acctdata.txt", "ACCTFILE", "ACCTDATA.ksds"))
    print(load("XREF", "cardxref.txt", "XREFFILE", "CARDXREF.ksds"))
    print(load("TCAT", "tcatbal.txt", "TCATBALF", "TCATBALF.ksds"))
    print(load("DISC", "discgrp.txt", "DISCGRP", "DISCGRP.ksds"))
    print(load("TRAN", None, "TRANFILE", "TRANSACT.ksds"))
    lines = (D / "dailytran.txt").read_bytes().splitlines()
    (W / "DALYTRAN.ps").write_bytes(b"".join(x.ljust(350) for x in lines))       # RECFM=F,LRECL=350: no line ends
    print(f"DALYTRAN.ps: {len(lines)} fixed-length records of 350 bytes")
    shutil.copy(D / "acctdata.txt", W / "ACCTDATA.before.txt")


if __name__ == "__main__":
    main()
