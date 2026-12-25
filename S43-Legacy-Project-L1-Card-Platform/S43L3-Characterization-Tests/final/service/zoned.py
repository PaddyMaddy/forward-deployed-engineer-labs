"""Zoned decimal (DISPLAY numeric) with an EBCDIC-style sign overpunch, as in mainframe text exports.

The last digit carries the sign: + uses { A B C D E F G H I (0-9), - uses } J K L M N O P Q R (0-9).
Example: PIC S9(04)V99 value 15.00 -> '00150{'; value -2.53 -> '00025L'.
"""
from __future__ import annotations

from decimal import Decimal

POS, NEG = "{ABCDEFGHI", "}JKLMNOPQR"


def encode(value: Decimal, digits: int, scale: int) -> str:
    n = int((abs(value) * (10 ** scale)).to_integral_value())
    text = str(n).rjust(digits, "0")
    if len(text) > digits:
        raise ValueError(f"{value} does not fit in {digits} digits")
    last = int(text[-1])
    return text[:-1] + (NEG[last] if value < 0 else POS[last])


def decode(text: str, scale: int) -> Decimal:
    last = text[-1]
    if last in POS:
        sign, d = 1, POS.index(last)
    elif last in NEG:
        sign, d = -1, NEG.index(last)
    elif last.isdigit():
        sign, d = 1, int(last)
    else:
        raise ValueError(f"not a zoned decimal: {text!r}")
    n = int(text[:-1] + str(d)) if len(text) > 1 else d
    return sign * Decimal(n).scaleb(-scale)
