"""Read a fixed-width batch extract (the nightly file a legacy system drops on a share) with an explicit layout.

Layout = list of (name, start, length) with 1-based start positions, exactly as the record layout document says.
Bad records are not dropped silently: they go to a reject list with the reason.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from decimal import Decimal, InvalidOperation
from pathlib import Path

AR_OPEN_ITEM = [("REC_TYPE", 1, 2), ("CUSTNO", 3, 10), ("INVNO", 13, 10), ("DUEDT", 23, 8), ("AMTCTS", 31, 12), ("DSPCD", 43, 2)]
RECORD_LENGTH = 44


@dataclass
class Result:
    rows: list[dict] = field(default_factory=list)
    rejects: list[tuple[int, str, str]] = field(default_factory=list)


def parse(path: Path, layout=AR_OPEN_ITEM, length: int = RECORD_LENGTH) -> Result:
    res = Result()
    for n, line in enumerate(path.read_text(encoding="ascii").splitlines(), 1):
        if line.startswith("HD") or line.startswith("TR"):
            continue                                  # header and trailer records
        if len(line) != length:
            res.rejects.append((n, line, f"length {len(line)} != {length}"))
            continue
        row = {name: line[start - 1: start - 1 + size] for name, start, size in layout}
        try:
            Decimal(row["AMTCTS"])
            int(row["DUEDT"])
        except (InvalidOperation, ValueError):
            res.rejects.append((n, line, "non-numeric amount or date"))
            continue
        res.rows.append(row)
    return res


def trailer_count(path: Path) -> int:
    last = path.read_text(encoding="ascii").splitlines()[-1]
    return int(last[2:12]) if last.startswith("TR") else -1
