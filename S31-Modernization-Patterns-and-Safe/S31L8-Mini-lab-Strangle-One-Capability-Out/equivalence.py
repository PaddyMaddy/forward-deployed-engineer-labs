"""Equivalence check for a parallel run: are the legacy and the new answers the same for the business?
Normalise first (drop fields that are allowed to differ, sort lists by a key, compare money as Decimal),
then report the differences with a path, so a mismatch can be explained, not just counted."""
from __future__ import annotations

from decimal import Decimal

RULES = {"ignore": {"SOURCE"}, "sort_lists_by": {"ROWS": "INV_NO"}, "decimal_fields": {"INV_AMT_CTS", "TAX_CTS"}}


def normalise(value, rules=RULES, key=None):
    if isinstance(value, dict):
        return {k: normalise(v, rules, k) for k, v in sorted(value.items()) if k not in rules["ignore"]}
    if isinstance(value, list):
        items = [normalise(v, rules) for v in value]
        sort_key = rules["sort_lists_by"].get(key)
        return sorted(items, key=lambda x: x.get(sort_key, "")) if sort_key else items
    if key in rules["decimal_fields"] and value is not None:
        return Decimal(str(value))
    return value


def diff(a, b, path="$") -> list[str]:
    if type(a) is not type(b):
        return [f"{path}: type {type(a).__name__} != {type(b).__name__}"]
    if isinstance(a, dict):
        out = []
        for k in sorted(set(a) | set(b)):
            if k not in a or k not in b:
                out.append(f"{path}.{k}: only in {'legacy' if k in a else 'new'}")
            else:
                out += diff(a[k], b[k], f"{path}.{k}")
        return out
    if isinstance(a, list):
        if len(a) != len(b):
            return [f"{path}: {len(a)} items in legacy, {len(b)} in new"]
        return [d for i, (x, y) in enumerate(zip(a, b)) for d in diff(x, y, f"{path}[{i}]")]
    return [] if a == b else [f"{path}: {a!r} != {b!r}"]


def compare(legacy: dict, new: dict) -> list[str]:
    return diff(normalise(legacy), normalise(new))
