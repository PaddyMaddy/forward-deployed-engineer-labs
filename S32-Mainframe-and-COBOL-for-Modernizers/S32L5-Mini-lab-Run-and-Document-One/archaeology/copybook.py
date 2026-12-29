"""Read COBOL copybooks into a field layout (offset, length, type), decode records, and generate a target schema.

Handles PIC X / A / 9 with S and V, edited pictures, USAGE DISPLAY / COMP / BINARY / COMP-5 / COMP-3, OCCURS,
REDEFINES, FILLER and 88-level conditions. Zoned decimals: the sign is an "overpunch" on the last digit
(ASCII files from CardDemo use { A-I for +0..+9 and } J-R for -0..-9; EBCDIC uses the zone nibble C/D/F).

    python -m archaeology.copybook carddemo/app/cpy/CVACT01Y.cpy carddemo/app/data/ASCII/acctdata.txt
"""
from __future__ import annotations

import re
import sys
from dataclasses import dataclass, field
from decimal import Decimal
from pathlib import Path

from archaeology.cobol_scan import code_lines


@dataclass
class Field:
    level: int
    name: str
    pic: str = ""
    usage: str = "DISPLAY"
    occurs: int = 1
    redefines: str | None = None
    children: list["Field"] = field(default_factory=list)
    conditions: dict[str, str] = field(default_factory=dict)
    offset: int = 0
    size: int = 0                       # size of ONE occurrence

    @property
    def is_group(self) -> bool:
        return not self.pic

    def digits(self) -> tuple[int, int]:
        """(integer digits, decimal digits) of a numeric picture."""
        p = expand(self.pic.upper())
        intpart, _, dec = p.partition("V")
        return intpart.count("9"), dec.count("9")

    @property
    def signed(self) -> bool:
        return self.pic.upper().startswith("S")

    @property
    def numeric(self) -> bool:
        return bool(self.pic) and set(expand(self.pic.upper())) <= set("S9V")


def expand(pic: str) -> str:
    return re.sub(r"(.)\((\d+)\)", lambda m: m.group(1) * int(m.group(2)), pic)


def storage(f: Field) -> int:
    p = expand(f.pic.upper())
    if f.usage in ("COMP-3", "PACKED-DECIMAL"):
        return (p.count("9") // 2) + 1
    if f.usage in ("COMP", "BINARY", "COMP-4", "COMP-5"):
        n = p.count("9")
        return 2 if n <= 4 else 4 if n <= 9 else 8
    return len(p.replace("V", "").replace("S", ""))


def parse(path: Path) -> Field:
    text = " ".join(code for _, code in code_lines(path))
    root = Field(0, "(root)")
    stack = [root]
    for stmt in filter(None, (s.strip() for s in re.split(r"\.(?=\s|$)", text))):
        m = re.match(r"(\d{1,2})\s+([\w-]+)(.*)", stmt)
        if not m:
            continue
        level, name, rest = int(m.group(1)), m.group(2).upper(), m.group(3).upper()
        if level == 88:
            stack[-1].conditions[name] = re.sub(r"^\s*VALUES?\s+(ARE\s+|IS\s+)?", "", rest).strip()
            continue
        f = Field(level, name)
        if pm := re.search(r"PIC(?:TURE)?\s+(?:IS\s+)?(\S+)", rest):
            f.pic = pm.group(1)
        if um := re.search(r"\b(COMP-3|COMP-5|COMP-4|COMP|BINARY|PACKED-DECIMAL)\b", rest):
            f.usage = um.group(1)
        if om := re.search(r"OCCURS\s+(\d+)", rest):
            f.occurs = int(om.group(1))
        if rm := re.search(r"REDEFINES\s+([\w-]+)", rest):
            f.redefines = rm.group(1)
        while stack[-1].level >= level:
            stack.pop()
        stack[-1].children.append(f)
        stack.append(f)
    layout(root, 0)
    return root.children[0] if len(root.children) == 1 else root


def layout(f: Field, offset: int) -> int:
    """Set offsets and sizes; returns the size of one occurrence."""
    f.offset = offset
    if not f.is_group:
        f.size = storage(f)
        return f.size
    pos, siblings = offset, {}
    for c in f.children:
        start = siblings[c.redefines].offset if c.redefines else pos
        size = layout(c, start)
        siblings[c.name] = c
        if not c.redefines:
            pos = start + size * c.occurs
    f.size = pos - offset
    return f.size


def leaves(f: Field, shift: int = 0, suffix: str = ""):
    """(field, absolute offset, name suffix) for every elementary field, expanding OCCURS at any level.
    Redefinitions are skipped: the first definition is decoded (list redefinitions separately)."""
    for c in f.children:
        if c.redefines:
            continue
        for i in range(c.occurs):
            sfx = suffix + (f"[{i + 1}]" if c.occurs > 1 else "")
            if c.is_group:
                yield from leaves(c, shift + i * c.size, sfx)
            else:
                yield c, c.offset + shift + i * c.size, sfx


OVERPUNCH = {**{"{": ("+", "0"), "}": ("-", "0")}, **{chr(ord("A") + i): ("+", str(i + 1)) for i in range(9)},
             **{chr(ord("J") + i): ("-", str(i + 1)) for i in range(9)},
             **{chr(ord("p") + i): ("-", str(i)) for i in range(10)}}


def zoned(text: str, decimals: int) -> Decimal:
    sign, last = OVERPUNCH.get(text[-1], ("+", text[-1]))
    digits = (text[:-1] + last).strip() or "0"
    return Decimal(sign + digits).scaleb(-decimals)


def packed(raw: bytes, decimals: int) -> Decimal:
    nibbles = "".join(f"{b:02X}" for b in raw)
    sign = "-" if nibbles[-1] in "DB" else "+"
    return Decimal(sign + nibbles[:-1]).scaleb(-decimals)


def decode(record: bytes, root: Field, encoding: str = "latin-1") -> dict:
    """encoding: 'latin-1' for ASCII extracts, 'cp037' for EBCDIC files straight from z/OS."""
    out = {}
    for f, start, sfx in leaves(root):
        if f.name == "FILLER":
            continue
        raw, key = record[start: start + f.size], f.name + sfx
        if f.usage in ("COMP-3", "PACKED-DECIMAL"):
            out[key] = packed(raw, f.digits()[1])
        elif f.usage in ("COMP", "BINARY", "COMP-4", "COMP-5"):
            out[key] = Decimal(int.from_bytes(raw, "big", signed=f.signed)).scaleb(-f.digits()[1])
        elif f.numeric:
            out[key] = zoned(raw.decode(encoding), f.digits()[1])
        else:
            out[key] = raw.decode(encoding).rstrip()
    return out


def ddl(root: Field, table: str) -> str:
    """A first PostgreSQL table for the record: a proposal to review, not a final model."""
    cols, seen = [], set()
    for f, _, sfx in leaves(root):
        if f.name == "FILLER" or f.name in seen:
            continue
        seen.add(f.name)
        col, note = f.name.lower().replace("-", "_"), ""
        if f.numeric:
            i, d = f.digits()
            typ = f"numeric({i + d},{d})" if d else ("bigint" if i > 9 else "integer")
        elif f.name.endswith("-DATE") and f.size == 10:
            typ, note = "date", "source is text YYYY-MM-DD: validate before casting"
        else:
            typ = f"varchar({f.size})"
        if sfx:
            typ, note = typ + "[]", "from OCCURS: or a child table"
        cols.append((f"    {col} {typ}", note))
    body = [d + ("," if n < len(cols) - 1 else "") + (f"  -- {note}" if note else "") for n, (d, note) in enumerate(cols)]
    return f"CREATE TABLE {table} (\n" + "\n".join(body) + "\n);"


def describe(root: Field) -> str:
    rows = [f"{'Field':<28}{'PIC':<16}{'Usage':<9}{'Offset':>7}{'Len':>5}"]
    def walk(f: Field, depth: int):
        for c in f.children:
            occ = f" x{c.occurs}" if c.occurs > 1 else ""
            red = f" (REDEFINES {c.redefines})" if c.redefines else ""
            rows.append(f"{'  ' * depth + c.name + occ + red:<28}{c.pic:<16}{c.usage if c.pic else '':<9}{c.offset:>7}{c.size * c.occurs:>5}")
            walk(c, depth + 1)
    walk(root, 0)
    rows.append(f"{'record length':<53}{root.size:>5}")
    return "\n".join(rows)


if __name__ == "__main__":
    rec = parse(Path(sys.argv[1]))
    print(describe(rec))
    if len(sys.argv) > 2:
        for line in Path(sys.argv[2]).read_bytes().splitlines()[:2]:
            print({k: str(v) for k, v in decode(line.ljust(rec.size), rec).items()})
