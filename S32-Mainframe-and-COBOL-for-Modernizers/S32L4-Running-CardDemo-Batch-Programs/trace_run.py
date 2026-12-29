"""Follow the program itself: run the -ftrace build of CBTRN02C on a few transactions and print which paragraphs
ran for each one (GnuCOBOL writes the trace when COB_SET_TRACE=Y).

    python trace_run.py 3        # first 3 daily transactions plus the first one that is rejected
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

W, T = Path("work"), Path("work_trace")


def main(n: int = 3) -> None:
    rejs = (W / "DALYREJS.ps").read_bytes() if (W / "DALYREJS.ps").exists() else b""     # from the full run
    rejected_ids = {rejs[i:i + 16] for i in range(0, len(rejs), 430)}
    shutil.rmtree(T, ignore_errors=True)
    subprocess.run([sys.executable, "setup_data.py"], check=True, capture_output=True)       # fresh files
    shutil.copytree(W, T)
    recs = [(T / "DALYTRAN.ps").read_bytes()[i:i + 350] for i in range(0, 350 * 300, 350)]
    pick = recs[:n] + [next(r for r in recs if r[:16] in rejected_ids)] if rejected_ids else recs[:n]
    (T / "DALYTRAN.ps").write_bytes(b"".join(pick))
    env = {**os.environ, "COB_SET_TRACE": "Y", "COB_TRACE_FILE": str(T / "trace.txt"), "COB_LIBRARY_PATH": "bin",
           **{f"DD_{k}": str(T / v) for k, v in {"DALYTRAN": "DALYTRAN.ps", "TRANFILE": "TRANSACT.ksds", "XREFFILE": "CARDXREF.ksds",
                                                  "DALYREJS": "DALYREJS.ps", "ACCTFILE": "ACCTDATA.ksds", "TCATBALF": "TCATBALF.ksds"}.items()}}
    subprocess.run(["bin/CBTRN02C_TRACE"], env=env, capture_output=True)
    paras = re.findall(r"Paragraph:\s+([\w-]+)", (T / "trace.txt").read_text(errors="replace"))
    flow, current = [], []
    for p in paras:
        if p == "1000-DALYTRAN-GET-NEXT" and current:
            flow.append(current)
            current = []
        if p.endswith("OPEN") or p.endswith("CLOSE"):
            continue
        current.append(p)
    flow.append(current)
    for i, (rec, steps) in enumerate(zip(pick, flow), 1):
        print(f"transaction {i} {rec[:16].decode()}: " + " > ".join(dict.fromkeys(steps)))
    print(f"(trace: {len(paras)} paragraph entries in {T / 'trace.txt'})")


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 3)
