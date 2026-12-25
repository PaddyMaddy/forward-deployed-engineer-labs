"""Run a CardDemo job on this PC from its own JCL: each EXEC PGM= step runs the compiled program, each DD statement
becomes an environment variable DD_<ddname> pointing at the local file for its dataset (config/datasets.json),
PARM= is passed the z/OS way (halfword length + text, via RUNPARM). Prints a JES-like step summary.

    python run_jcl.py carddemo/app/jcl/POSTTRAN.jcl
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from pathlib import Path

from archaeology.jcl import statements, steps

SKIP = {"STEPLIB", "SYSPRINT", "SYSOUT", "SYSUDUMP", "(concat)"}


def parms(jcl: Path) -> dict[str, str]:
    out = {}
    for name, op, ops in statements(jcl):
        if op == "EXEC" and (m := re.search(r"PARM='([^']*)'", ops)):
            out[name] = m.group(1)
    return out


def plan(jcl: Path, dsmap: dict) -> list[dict]:
    p = parms(jcl)
    result = []
    for s in steps(jcl):
        env, missing = {}, []
        for dd, info in s["dds"].items():
            if dd in SKIP:
                continue
            if info["dsn"] in dsmap:
                env[f"DD_{dd}"] = dsmap[info["dsn"]]
            else:
                missing.append(f"{dd}={info['dsn']}")
        result.append({"step": s["step"], "program": s["program"], "parm": p.get(s["step"]), "env": env, "missing": missing})
    return result


def run(jcl: Path, dsmap: dict, sysout: Path) -> int:
    worst = 0
    for st in plan(jcl, dsmap):
        if st["missing"]:
            print(f"{st['step']:<8} {st['program']:<9} NOT RUN: no local file for {', '.join(st['missing'])}")
            return 12
        cmd = ["bin/RUNPARM", f"{st['program']} {st['parm']}"] if st["parm"] else [f"bin/{st['program']}"]
        env = {**os.environ, **st["env"], "COB_LIBRARY_PATH": "bin"}
        proc = subprocess.run(cmd, env=env, capture_output=True, text=True)
        out = proc.stdout
        rc = proc.returncode
        if st["parm"] and (m := re.search(r"RC=([+-]?\d+)", out)):
            rc = int(m.group(1))
        sysout.parent.mkdir(exist_ok=True)
        sysout.write_text(out + proc.stderr)
        print(f"{st['step']:<8} {st['program']:<9} RC={rc:04d}   DDs: {', '.join(k[3:] for k in st['env'])}   SYSOUT -> {sysout}")
        worst = max(worst, rc)
    print(f"JOB {jcl.stem} ENDED, MAXCC={worst:04d}")
    return worst


if __name__ == "__main__":
    jcl = Path(sys.argv[1])
    dsmap = json.loads(Path("config/datasets.json").read_text())
    dsmap = {k: v for k, v in dsmap.items() if not k.startswith("_")}
    sys.exit(0 if run(jcl, dsmap, Path("work") / f"{jcl.stem}.sysout.txt") <= 4 else 1)
