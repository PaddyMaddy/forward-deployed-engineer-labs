"""First 10 minutes of an AI incident: what changed, when, how bad, which kind of AI failure, and what to do first.

    python triage.py incident/metrics.csv incident/deploys.jsonl
Each signal is compared with its own baseline (the first 30 minutes). A signal is anomalous when it is above
baseline mean + 4 standard deviations (and a floor) for 3 minutes in a row.
"""
from __future__ import annotations

import csv
import json
import statistics
import sys
from datetime import datetime

SIGNALS = {   # signal -> (kind of failure, floor ratio or value, runbook section)
    "idk_rate":      ("retrieval quality drop", 0.10, "runbooks/ai-answer-quality.md#1-retrieval-quality-drop"),
    "thumbs_down":   ("answer quality complaints", 3, "runbooks/ai-answer-quality.md#1-retrieval-quality-drop"),
    "provider_429":  ("model API failure (rate limiting)", 1, "runbooks/ai-answer-quality.md#2-model-api-failures"),
    "p95_ms":        ("latency", 2000, "runbooks/ai-answer-quality.md#2-model-api-failures"),
    "error_rate":    ("availability", 0.01, "runbooks/ai-answer-quality.md#2-model-api-failures"),
    "vector_p95_ms": ("vector store", 200, "runbooks/ai-answer-quality.md#3-vector-store-or-pipeline-failure"),
}


def load(path: str) -> list[dict]:
    rows = list(csv.DictReader(open(path, encoding="utf-8")))
    for r in rows:
        for k in list(r):
            if k != "time_utc":
                r[k] = float(r[k])
        r["idk_rate"] = r["idk_answers"] / r["requests"]
        r["error_rate"] = r["errors_5xx"] / r["requests"]
    return rows


def episodes(rows: list[dict], sig: str, floor: float, baseline_minutes: int = 30) -> list[tuple[str, str, float]]:
    base = [r[sig] for r in rows[:baseline_minutes]]
    limit = max(statistics.mean(base) + 4 * statistics.pstdev(base), floor)
    out, start, run, peak = [], None, 0, 0.0
    for r in rows + [{"time_utc": "end", sig: -1}]:
        if r[sig] > limit:
            run += 1; peak = max(peak, r[sig]); start = start or r["time_utc"]
        else:
            if run >= 3:
                if out and minutes(start) - minutes(out[-1][1]) <= 10:      # merge flaps less than 10 min apart
                    out[-1] = (out[-1][0], r["time_utc"], max(out[-1][2], peak))
                else:
                    out.append((start, r["time_utc"], peak))
            start, run, peak = None, 0, 0.0
    return out


def minutes(hhmm: str) -> int:
    return 24 * 60 if hhmm == "end" else int(hhmm[:2]) * 60 + int(hhmm[3:])


def triage(metrics_path: str, deploys_path: str) -> dict:
    rows = load(metrics_path)
    deploys = [json.loads(l) for l in open(deploys_path, encoding="utf-8") if l.strip()]
    found = []
    for sig, (kind, floor, runbook) in SIGNALS.items():
        for start, end, peak in episodes(rows, sig, floor):
            found.append({"signal": sig, "kind": kind, "start": start, "end": end, "peak": peak, "runbook": runbook})
    found.sort(key=lambda e: e["start"])
    for e in found:
        t = datetime.strptime("2026-11-30T" + e["start"], "%Y-%m-%dT%H:%M")
        near = [d for d in deploys if d["time_utc"].startswith("2026-11-30") and
                0 <= (t - datetime.strptime(d["time_utc"][:16], "%Y-%m-%dT%H:%M")).total_seconds() <= 15 * 60]
        e["suspect"] = near[-1] if near else None
    total = sum(r["requests"] for r in rows)
    idk_excess = sum(max(0.0, r["idk_rate"] - 0.03) * r["requests"] for r in rows)
    sev = "SEV2" if idk_excess / total > 0.05 else "SEV3"
    return {"episodes": found, "severity": sev, "bad_answers_estimate": int(idk_excess), "requests": int(total)}


if __name__ == "__main__":
    r = triage(*(sys.argv[1:3] or ["incident/metrics.csv", "incident/deploys.jsonl"]))
    print(f"{'start':>5}-{'end':<5} {'signal':<14}{'peak':>8}  kind / suspect change")
    for e in r["episodes"]:
        d = e["suspect"]
        sus = f"  <- {d['release'] if d['release'] != '-' else d['by']}: {d['change']}" if d else ""
        peak = f"{e['peak']:.0%}" if e["peak"] < 1 else f"{e['peak']:.0f}"
        print(f"{e['start']:>5}-{e['end']:<5} {e['signal']:<14}{peak:>8}  {e['kind']}{sus}")
    print(f"severity {r['severity']}: about {r['bad_answers_estimate']:,} extra 'I don't know' answers out of {r['requests']:,} requests")
    first = r["episodes"][0]
    print(f"first action: {first['runbook']}" + (f" -> consider rollback of {first['suspect']['release']}" if first["suspect"] else ""))
