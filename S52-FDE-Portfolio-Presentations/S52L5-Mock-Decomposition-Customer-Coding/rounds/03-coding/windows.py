"""Mock coding round: merge maintenance windows and find free slots. O(n log n) for the sort, O(n) after."""
from __future__ import annotations


def merge(windows: list[tuple[int, int]]) -> list[tuple[int, int]]:
    out: list[list[int]] = []
    for s, e in sorted(w for w in windows if w[0] < w[1]):
        if out and s <= out[-1][1]:                 # overlapping or touching
            out[-1][1] = max(out[-1][1], e)
        else:
            out.append([s, e])
    return [(s, e) for s, e in out]


def free_slots(windows: list[tuple[int, int]], need: int, day_start: int = 0, day_end: int = 1440) -> list[tuple[int, int]]:
    slots, cursor = [], day_start
    for s, e in merge(windows):
        if e <= day_start or s >= day_end:
            continue
        if s - cursor >= need:
            slots.append((cursor, s))
        cursor = max(cursor, e)
    if day_end - cursor >= need:
        slots.append((cursor, day_end))
    return slots
