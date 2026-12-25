"""Run several implementations of the interest job on the same input and compare each with the legacy golden output.

    python transform/compare_impl.py
    python transform/compare_impl.py --impl "transform-java=bash run_intcalc.sh"   # add AWS Transform's build
Every implementation follows the DD contract: input/output files from DD_* environment variables, run date as argument.
"""
from __future__ import annotations

import argparse
import os
import shlex
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools.compare_outputs import compare  # noqa: E402

DEFAULT = {"python-rebuild": f"{shlex.quote(sys.executable)} -m service.batch_dd"}


def legacy_cmd() -> str | None:
    if not shutil.which("cobc"):
        return None
    (ROOT / "build").mkdir(exist_ok=True)
    subprocess.run(["cobc", "-x", "-fsign=EBCDIC", "-I", str(ROOT / "legacy/cpy"), "-o", str(ROOT / "build/INTCALC"),
                    str(ROOT / "legacy/cbl/INTCALC.cbl")], check=True)
    return str(ROOT / "build/INTCALC")


def run_impl(name: str, cmd: str, date: str) -> dict:
    out = ROOT / "out" / "compare" / name
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir(parents=True)
    data = ROOT / "legacy" / "data"
    env = dict(os.environ, DD_TCATBAL=str(data / "TCATBAL.dat"), DD_DISCGRP=str(data / "DISCGRP.dat"), DD_ACCTIN=str(data / "ACCTDATA.dat"),
               DD_ACCTOUT=str(out / "ACCTOUT.dat"), DD_TRANOUT=str(out / "TRANOUT.dat"))
    t = time.perf_counter()
    p = subprocess.run(shlex.split(cmd) + [date], env=env, cwd=ROOT, capture_output=True, text=True)
    secs = time.perf_counter() - t
    if p.returncode:
        return {"name": name, "ok": False, "diffs": [f"exit code {p.returncode}: {p.stderr.strip()[:200]}"], "seconds": secs}
    missing = [f for f in ("ACCTOUT.dat", "TRANOUT.dat") if not (out / f).exists()]
    diffs = [f"no output file {f}" for f in missing] if missing else compare(ROOT / "tests" / "golden", out)
    return {"name": name, "ok": not diffs, "diffs": diffs, "seconds": secs}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--impl", action="append", default=[], help="name=command")
    ap.add_argument("--date", default="2026-11-30")
    a = ap.parse_args()
    impls = dict(DEFAULT)
    if (lc := legacy_cmd()):
        impls = {"legacy-cobol": lc, **impls}
    impls.update(dict(i.split("=", 1) for i in a.impl))
    print(f"{'implementation':<18}{'result':<12}{'seconds':>8}  differences vs golden")
    for name, cmd in impls.items():
        r = run_impl(name, cmd, a.date)
        print(f"{r['name']:<18}{'IDENTICAL' if r['ok'] else 'DIFFERENT':<12}{r['seconds']:>8.2f}  {len(r['diffs'])}" + ("" if r["ok"] else ": " + "; ".join(r["diffs"][:3])))
