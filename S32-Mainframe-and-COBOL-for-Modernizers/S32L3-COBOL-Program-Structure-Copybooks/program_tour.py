"""Program tour: the shape of a COBOL program at a glance (divisions, sections, files, copybooks, paragraphs,
CICS commands) and whether it is batch or online. Works on CardDemo and on your own programs.

    python program_tour.py carddemo/app/cbl/CBACT01C.cbl carddemo/app/cbl/COACTVWC.cbl
"""
from __future__ import annotations

import re
import sys
from collections import Counter
from pathlib import Path

from archaeology.cobol_scan import code_lines, statements


def tour(path: Path) -> dict:
    divisions, sections, copies, selects, paragraphs, cics = [], [], [], [], [], Counter()
    in_proc = False
    for n, s in statements(path):
        up = s.upper().strip()
        if m := re.match(r"([\w-]+)\s+DIVISION", up):
            divisions.append((m.group(1), n))
            in_proc = m.group(1) == "PROCEDURE"
        elif m := re.match(r"([\w-]+)\s+SECTION\.", up):
            sections.append((m.group(1), n))
        if m := re.search(r"\bCOPY\s+([\w-]+)", up):
            copies.append(m.group(1))
        if m := re.search(r"SELECT\s+([\w-]+)\s+ASSIGN\s+TO\s+([\w-]+)", up):
            selects.append(f"{m.group(1)} -> DD {m.group(2)}")
        if "EXEC CICS" in up:
            cics[" ".join(re.search(r"EXEC CICS\s+(\w+)(?:\s+(MAP|PROGRAM|TRANSID|DATASET|FILE))?", up).groups(default="")).strip()] += 1
        if in_proc and s[:1] not in (" ", "") and re.match(r"[\w-]+\.\s*$", s.strip()) and "DIVISION" not in up:
            paragraphs.append(s.strip().rstrip("."))
    kind = "online (CICS)" if cics else "batch"
    return {"program": path.stem.upper(), "kind": kind, "divisions": divisions, "sections": sections, "copybooks": copies,
            "files": selects, "paragraphs": paragraphs, "cics": dict(cics), "lines": sum(1 for _ in code_lines(path))}


def show(t: dict) -> str:
    out = [f"== {t['program']}: {t['kind']}, {t['lines']} code lines",
           "divisions : " + ", ".join(f"{d} (line {n})" for d, n in t["divisions"]),
           "sections  : " + ", ".join(d for d, _ in t["sections"]),
           "copybooks : " + ", ".join(t["copybooks"]),
           "files     : " + ("; ".join(t["files"]) or "(none: online programs use CICS file commands)"),
           f"paragraphs: {len(dict.fromkeys(t['paragraphs']))} (first: {', '.join(list(dict.fromkeys(t['paragraphs']))[:4])})"]
    if t["cics"]:
        out.append("CICS      : " + ", ".join(f"{k} x{v}" for k, v in sorted(t["cics"].items(), key=lambda x: -x[1])))
    return "\n".join(out)


if __name__ == "__main__":
    for p in sys.argv[1:]:
        print(show(tour(Path(p))), "\n")
