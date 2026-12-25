"""Read JCL into steps, programs and datasets, then join with the COBOL programs to say which step READS and
which WRITES each dataset (data lineage of a batch flow).

    python -m archaeology.jcl carddemo/app/jcl/POSTTRAN.jcl carddemo/app/cbl
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

from archaeology.cobol_scan import code_lines


def statements(path: Path) -> list[tuple[str, str, str]]:
    """(name, op, operands) per JCL statement, continuation lines joined, comments (//*) dropped."""
    out, cur = [], None
    for raw in path.read_text(encoding="latin-1").splitlines():
        line = raw[:72]
        if line.startswith("//*") or not line.startswith("//"):
            continue
        m = re.match(r"//(\S*)\s+(\S+)\s*(.*)", line)
        if m and m.group(1) == "" and cur:                         # continuation
            cur[2] += m.group(2) + m.group(3).split(" ")[0]
            continue
        if m:
            cur = [m.group(1), m.group(2), m.group(3).split(" ")[0]]
            out.append(cur)
    return [tuple(x) for x in out]


def steps(path: Path) -> list[dict]:
    result, step = [], None
    for name, op, ops in statements(path):
        if op == "EXEC":
            pgm = re.search(r"PGM=([\w#@$]+)", ops)
            step = {"step": name, "program": pgm.group(1) if pgm else ops.split(",")[0], "dds": {}}
            result.append(step)
        elif op == "DD" and step is not None:
            dsn = re.search(r"DSN=([\w.()+-]+)", ops)
            disp = re.search(r"DISP=\(?([A-Z]+)", ops)
            step["dds"][name or "(concat)"] = {"dsn": dsn.group(1) if dsn else ops[:30], "disp": disp.group(1) if disp else ""}
    return result


def open_modes(program: Path) -> dict[str, str]:
    """DD name -> INPUT / OUTPUT / I-O / EXTEND, from SELECT ... ASSIGN TO <dd> and OPEN statements."""
    text = " ".join(c for _, c in code_lines(program)).upper()
    fd_to_dd = {m.group(1): m.group(2) for m in re.finditer(r"SELECT\s+([\w-]+)\s+ASSIGN\s+TO\s+([\w-]+)", text)}
    modes = {}
    for m in re.finditer(r"OPEN\s+(INPUT|OUTPUT|I-O|EXTEND)\s+([\w-]+)", text):
        if m.group(2) in fd_to_dd:
            modes[fd_to_dd[m.group(2)]] = m.group(1)
    return modes


def lineage(jcl: Path, cbl_dir: Path) -> list[dict]:
    rows = []
    for s in steps(jcl):
        src = next((p for p in cbl_dir.glob("*") if p.stem.upper() == s["program"]), None)
        modes = open_modes(src) if src else {}
        for dd, info in s["dds"].items():
            if dd in ("STEPLIB", "SYSPRINT", "SYSOUT", "SYSUDUMP", "(concat)"):
                continue
            mode = modes.get(dd, "?" if src else "(utility)")
            rows.append({"step": s["step"], "program": s["program"], "dd": dd, "dataset": info["dsn"], "disp": info["disp"],
                         "mode": mode, "direction": {"INPUT": "reads", "OUTPUT": "writes", "I-O": "updates", "EXTEND": "appends"}.get(mode, mode)})
    return rows


if __name__ == "__main__":
    for r in lineage(Path(sys.argv[1]), Path(sys.argv[2])):
        print(f"{r['step']:<8}{r['program']:<10}{r['dd']:<10}{r['direction']:<9}{r['dataset']}  (DISP={r['disp']})")
