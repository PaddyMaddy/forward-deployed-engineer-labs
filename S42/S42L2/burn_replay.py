"""Replay 30 days of per-minute traffic through the multiwindow burn-rate alerts and report when each fires.

The traffic is synthetic and reproducible: a quiet month with one sharp outage (day 12) and one slow leak (days 21-23).
    python burn_replay.py
"""
from __future__ import annotations

import random
from collections import deque

from slo_calc import WINDOW_MINUTES, Budget, load


def month(seed: int = 42) -> list[tuple[int, int]]:
    rng = random.Random(seed)
    series = []
    for minute in range(30 * 24 * 60):
        day, hour = divmod(minute // 60, 24)
        req = int(60 + 60 * (8 <= hour < 20)) + rng.randint(-5, 5)          # business hours busier
        rate = 0.0008
        if day == 11 and 14 * 60 <= minute % 1440 < 14 * 60 + 40:           # day 12, 14:00-14:40: model provider outage
            rate = 0.25
        if 20 <= day <= 22:                                                   # days 21-23: slow leak after a bad config
            rate = 0.008
        bad = sum(rng.random() < rate for _ in range(req))
        series.append((req, bad))
    return series


def replay(series: list[tuple[int, int]], cfg: dict) -> list[str]:
    b = Budget(cfg["slos"][0]["objective"], cfg["window_days"])
    wins = {w: deque() for w in WINDOW_MINUTES}
    sums = {w: [0, 0] for w in WINDOW_MINUTES}
    firing, events = {}, []
    for t, (req, bad) in enumerate(series):
        for w, q in wins.items():
            q.append((req, bad)); sums[w][0] += req; sums[w][1] += bad
            if len(q) > WINDOW_MINUTES[w]:
                r0, b0 = q.popleft(); sums[w][0] -= r0; sums[w][1] -= b0
        if t % 5:
            continue                                                          # Prometheus evaluates every few minutes
        for rule in cfg["alerting"]:
            key = (rule["severity"], rule["long"])
            ratio = lambda w: sums[w][1] / max(sums[w][0], 1)
            on = b.burn_rate(ratio(rule["long"])) > rule["burn_rate"] and b.burn_rate(ratio(rule["short"])) > rule["burn_rate"]
            if on and key not in firing:
                firing[key] = t
                events.append(f"day {t // 1440 + 1:2d} {t % 1440 // 60:02d}:{t % 60:02d}  FIRING   {rule['severity']:6} "
                              f"{rule['burn_rate']}x over {rule['long']}  (burn now {b.burn_rate(ratio(rule['long'])):.1f}x)")
            elif not on and key in firing:
                start = firing.pop(key)
                events.append(f"day {t // 1440 + 1:2d} {t % 1440 // 60:02d}:{t % 60:02d}  RESOLVED {rule['severity']:6} "
                              f"{rule['burn_rate']}x over {rule['long']}  (after {t - start} min)")
    total = sum(r for r, _ in series); bad = sum(x for _, x in series)
    events.append(f"month: {total:,} answers, {bad:,} failed, availability {(total - bad) / total:.3%}, "
                  f"budget remaining {b.remaining(total - bad, total):.1%}")
    return events


if __name__ == "__main__":
    print("\n".join(replay(month(), load())))
