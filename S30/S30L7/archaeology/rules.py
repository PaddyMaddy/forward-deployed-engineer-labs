"""Business-rule candidates: decisions (IF / EVALUATE / WHEN) that set a code, a status or a message, with the
exact source lines as evidence. A person (or an AI assistant) turns candidates into rules; nothing is a rule
until it is traced to lines like these.

    python -m archaeology.rules carddemo/app/cbl/CBTRN02C.cbl
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

from archaeology.cobol_scan import code_lines


NOISE = re.compile(r"-STATUS\s*=|APPL-AOK|APPL-EOF|END-OF-FILE")      # file-status plumbing, not business rules


def candidates(path: Path) -> list[dict]:
    lines = list(code_lines(path))
    out = []
    for i, (n, code) in enumerate(lines):
        up = code.upper().strip()
        if (not re.match(r"(IF|WHEN|EVALUATE)\b", up) and "INVALID KEY" not in up) or NOISE.search(up):
            continue
        window = lines[i: i + 7]
        sets = [(m, c.strip()) for m, c in window[1:] if re.search(r"\bMOVE\s+('[^']*'|\d+)\s+TO\b|\bTO\s+[\w-]*(REASON|STATUS|MSG|MESSAGE|CODE)", c.upper())]
        msgs = [re.search(r"'([^']{6,})'", c).group(1) for _, c in window if re.search(r"'([^']{6,})'", c)]
        if sets:
            out.append({"file": path.name, "line": n, "condition": up, "sets": [s for _, s in sets][:3],
                        "message": msgs[0] if msgs else "", "evidence": f"{path.name}:{n}-{window[-1][0]}"})
    return out


if __name__ == "__main__":
    for c in candidates(Path(sys.argv[1])):
        print(f"{c['evidence']:<22} {c['condition'][:46]:<46} -> {c['message'] or '; '.join(c['sets'])[:40]}")
