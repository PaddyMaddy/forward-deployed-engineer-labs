"""First-hour look at a mainframe code base: what kinds of files, how many, how many lines.

    python tools/quick_scan.py vendor/carddemo/app
"""
from __future__ import annotations

import sys
from collections import Counter
from pathlib import Path

KINDS = {".cbl": "COBOL program", ".cpy": "Copybook", ".jcl": "JCL job", ".prc": "JCL procedure", ".proc": "JCL procedure",
         ".bms": "BMS map (CICS screen)", ".csd": "CICS definitions", ".ddl": "Db2 DDL", ".dcl": "Db2 DCLGEN", ".ctl": "Control card",
         ".asm": "Assembler", ".mac": "Assembler macro", ".psb": "IMS PSB", ".dbd": "IMS DBD", ".ps": "Data file (dataset)"}


def scan(root: Path) -> list[tuple[str, int, int]]:
    files, lines = Counter(), Counter()
    for p in root.rglob("*"):
        if p.is_file():
            kind = KINDS.get(p.suffix.lower(), "other")
            files[kind] += 1
            if kind not in ("other", "Data file (dataset)"):
                lines[kind] += sum(1 for _ in p.open(encoding="latin-1"))
    return sorted(((k, files[k], lines[k]) for k in files), key=lambda x: -x[1])


if __name__ == "__main__":
    root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/carddemo/app")
    rows = scan(root)
    print(f"{'kind':<24}{'files':>6}{'lines':>8}")
    for k, n, l in rows:
        print(f"{k:<24}{n:>6}{l:>8}")
    print(f"{'total (code)':<24}{sum(n for k, n, _ in rows if k not in ('other', 'Data file (dataset)')):>6}{sum(l for *_, l in rows):>8}")
