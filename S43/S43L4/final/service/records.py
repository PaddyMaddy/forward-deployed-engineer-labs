"""Fixed-width record layouts of the interest batch files (from the copybooks in legacy/cpy).

Each layout is a list of (field, length, kind, scale): kind X = text, 9 = unsigned number, S = signed zoned decimal.
Lines are read the way GnuCOBOL LINE SEQUENTIAL files are written: trailing spaces removed, so short lines are padded.
"""
from __future__ import annotations

from decimal import Decimal
from pathlib import Path

from .zoned import decode, encode

LAYOUTS = {
    "TCATBAL": [("acct_id", 11, "9", 0), ("type_cd", 2, "X", 0), ("cat_cd", 4, "9", 0), ("bal", 11, "S", 2), ("filler", 22, "X", 0)],
    "DISCGRP": [("group_id", 10, "X", 0), ("type_cd", 2, "X", 0), ("cat_cd", 4, "9", 0), ("int_rate", 6, "S", 2), ("filler", 28, "X", 0)],
    "ACCOUNT": [("acct_id", 11, "9", 0), ("active", 1, "X", 0), ("curr_bal", 12, "S", 2), ("credit_limit", 12, "S", 2),
                ("cyc_credit", 12, "S", 2), ("cyc_debit", 12, "S", 2), ("group_id", 10, "X", 0), ("card_num", 16, "X", 0), ("filler", 14, "X", 0)],
    "TRAN": [("tran_id", 16, "X", 0), ("type_cd", 2, "X", 0), ("cat_cd", 4, "9", 0), ("source", 10, "X", 0), ("desc", 40, "X", 0),
             ("amt", 11, "S", 2), ("card_num", 16, "X", 0), ("acct_id", 11, "9", 0), ("proc_ts", 26, "X", 0), ("filler", 14, "X", 0)],
}


def record_length(layout: str) -> int:
    return sum(f[1] for f in LAYOUTS[layout])


def parse(line: str, layout: str) -> dict:
    line = line.rstrip("\r\n").ljust(record_length(layout))
    out, pos = {}, 0
    for name, length, kind, scale in LAYOUTS[layout]:
        raw = line[pos:pos + length]
        pos += length
        if name == "filler":
            continue
        out[name] = raw.rstrip() if kind == "X" else int(raw) if kind == "9" else decode(raw, scale)
    return out


def fmt(rec: dict, layout: str) -> str:
    parts = []
    for name, length, kind, scale in LAYOUTS[layout]:
        v = rec.get(name, "" if kind == "X" else 0)
        if kind == "X":
            parts.append(str(v)[:length].ljust(length))
        elif kind == "9":
            parts.append(str(int(v)).rjust(length, "0"))
        else:
            parts.append(encode(Decimal(v), length, scale))
    return "".join(parts).rstrip()            # LINE SEQUENTIAL drops trailing spaces


def read_file(path: Path, layout: str) -> list[dict]:
    return [parse(l, layout) for l in Path(path).read_text(encoding="ascii").splitlines() if l.strip()]


def write_file(path: Path, rows: list[dict], layout: str) -> None:
    Path(path).write_text("".join(fmt(r, layout) + "\n" for r in rows), encoding="ascii")
