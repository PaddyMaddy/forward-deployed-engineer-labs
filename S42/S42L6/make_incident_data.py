"""Write the per-minute telemetry of the incident morning (sample data, reproducible) to incident/metrics.csv.
Signals as a Grafana dashboard would show them: requests, 5xx errors, p95 latency, 'I don't know' answers,
thumbs-down feedback, model provider 429s, vector store latency."""
import csv
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path

START = datetime(2026, 11, 30, 9, 0, tzinfo=timezone.utc)


def rows(seed: int = 5) -> list[dict]:
    rng = random.Random(seed)
    out = []
    for m in range(150):                                   # 09:00 to 11:29
        t = START + timedelta(minutes=m)
        req = 80 + rng.randint(-6, 6)
        idk, down, r429, p95, vec = 0.03, 0.04, 0, 1150, 35
        if t >= START.replace(minute=42) and t < START.replace(hour=10, minute=58):   # v43 live 09:42 to the rollback at 10:58
            idk, down = 0.47, 0.31
        if START.replace(hour=10, minute=5) <= t < START.replace(hour=10, minute=12):   # model provider rate limiting
            r429, p95 = 9, 2650
        out.append({"time_utc": t.strftime("%H:%M"), "requests": req,
                    "errors_5xx": sum(rng.random() < 0.002 for _ in range(req)) + (r429 // 3),
                    "p95_ms": int(p95 * rng.uniform(0.93, 1.07)), "idk_answers": sum(rng.random() < idk for _ in range(req)),
                    "thumbs_down": sum(rng.random() < down for _ in range(req // 4)), "provider_429": r429,
                    "vector_p95_ms": int(vec * rng.uniform(0.8, 1.2))})
    return out


if __name__ == "__main__":
    p = Path(__file__).parent / "incident" / "metrics.csv"
    with p.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows()[0]))
        w.writeheader(); w.writerows(rows())
    print(f"wrote {p.name}: {len(rows())} minutes")
