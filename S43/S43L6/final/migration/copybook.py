"""Read a COBOL copybook and turn it into a record layout, so data conversion follows the copybook, not guesswork.

Supports the PIC clauses found in record copybooks: X(n), 9(n), S9(n)V9(m) / V99, with USAGE DISPLAY (zoned),
COMP-3 / PACKED-DECIMAL (packed) and COMP / BINARY. OCCURS and REDEFINES are reported, not expanded (handle them
by hand: they are exactly where conversions go wrong).

    python -m migration.copybook legacy/cpy/PMACCT.cpy
"""
from __future__ import annotations

import re
import sys
from decimal import Decimal
from pathlib import Path

LINE = re.compile(r"^\s*(\d\d)\s+([A-Z0-9-]+)(.*?)\.\s*$", re.I)
PIC = re.compile(r"PIC(?:TURE)?\s+(\S+)", re.I)


def expand(pic: str) -> str:
    return re.sub(r"(.)\((\d+)\)", lambda m: m.group(1) * int(m.group(2)), pic.upper())


def parse_pic(pic: str, usage: str) -> tuple[int, str, int, int]:
    """-> (byte length, kind, digits, scale). kind: X text, 9 unsigned, S signed."""
    p = expand(pic)
    if set(p) <= {"X"}:
        return len(p), "X", 0, 0
    signed = p.startswith("S")
    body = p.lstrip("S")
    int_part, _, dec = body.partition("V")
    digits, scale = len(int_part) + len(dec), len(dec)
    if usage in ("COMP-3", "PACKED-DECIMAL"):
        size = digits // 2 + 1
    elif usage in ("COMP", "BINARY", "COMP-4", "COMP-5"):
        size = 2 if digits <= 4 else 4 if digits <= 9 else 8
    else:
        size = digits
    return size, "S" if signed else "9", digits, scale


def layout(text: str) -> list[dict]:
    """Elementary items with PIC, in order, with their byte offsets. FILLER items keep their place."""
    src = []
    for raw in text.splitlines():
        code = raw[6:72] if len(raw) > 6 and raw[6:7] in (" ", "-") and raw[:6].strip().isdigit() else raw
        code = code.split("*>")[0]
        if code.strip().startswith("*"):
            continue
        src.append(code)
    out, pos = [], 0
    for stmt in " ".join(src).split("."):
        m = LINE.match(stmt.strip() + ".")
        if not m:
            continue
        level, name, rest = m.group(1), m.group(2).upper(), m.group(3).upper()
        pm = PIC.search(rest)
        if "REDEFINES" in rest or "OCCURS" in rest:
            raise ValueError(f"{name}: REDEFINES/OCCURS need a manual mapping")
        if not pm:
            continue                                            # group item
        usage = next((u for u in ("COMP-3", "PACKED-DECIMAL", "COMP-5", "COMP-4", "COMP", "BINARY") if u in rest), "DISPLAY")
        size, kind, digits, scale = parse_pic(pm.group(1), usage)
        out.append({"name": name, "level": int(level), "offset": pos, "length": size, "kind": kind, "digits": digits,
                    "scale": scale, "usage": usage})
        pos += size
    return out


def unpack_comp3(raw: bytes, scale: int) -> Decimal:
    """Packed decimal: two digits per byte, last nibble is the sign (C/F = +, D = -)."""
    nibbles = "".join(f"{b:02X}" for b in raw)
    digits, sign = nibbles[:-1], nibbles[-1]
    if not digits.isdigit() or sign not in "CDF":
        raise ValueError(f"bad packed field {raw.hex()}")
    value = Decimal(int(digits)).scaleb(-scale)
    return -value if sign == "D" else value


if __name__ == "__main__":
    for f in layout(Path(sys.argv[1]).read_text(encoding="utf-8")):
        print(f"{f['offset']:>4} {f['length']:>3}  {f['name']:<20} {f['kind']} digits={f['digits']} scale={f['scale']} {f['usage']}")
