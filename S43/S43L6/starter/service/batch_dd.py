"""Run the Python interest service with the same DD contract as the legacy job (DD_TCATBAL, DD_DISCGRP, DD_ACCTIN,
DD_ACCTOUT, DD_TRANOUT and the run date as the only argument), so any implementation can be swapped in a comparison.

    DD_TCATBAL=... DD_DISCGRP=... DD_ACCTIN=... DD_ACCTOUT=... DD_TRANOUT=... python -m service.batch_dd 2026-11-30
"""
import os
import sys
from pathlib import Path

from .interest import run
from .records import read_file, write_file

if __name__ == "__main__":
    e = os.environ
    r = run(read_file(Path(e["DD_TCATBAL"]), "TCATBAL"), read_file(Path(e["DD_DISCGRP"]), "DISCGRP"),
            read_file(Path(e["DD_ACCTIN"]), "ACCOUNT"), sys.argv[1])
    write_file(Path(e["DD_ACCTOUT"]), r.accounts, "ACCOUNT")
    write_file(Path(e["DD_TRANOUT"]), r.transactions, "TRAN")
    print(f"interest transactions : {r.stats['transactions']:07d}\ntotal interest posted : {r.stats['total_interest']}")
