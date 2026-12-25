"""Offline evaluation of the intake assistant against the AI spec's launch thresholds.

python evals/run_evals.py   -> table + evals/report.json; exit 1 if any threshold fails
"""
from __future__ import annotations

import json
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from intake.graph import build, run  # noqa: E402
from llmops.cost import CostTracker  # noqa: E402

THRESHOLDS = {"route_accuracy": 0.90, "citation_accuracy": 0.95, "extraction_accuracy": 0.95, "fast_track_false_positives": 0}


def materialise(case: dict, folder: Path) -> Path:
    pack = folder / case["id"]
    (pack / "photos").mkdir(parents=True)
    (pack / "claim_form.txt").write_text("\n".join(f"{k}: {v}" for k, v in case["form"].items()) + "\n", encoding="utf-8")
    (pack / "photos" / "photo.jpg.labels.json").write_text(json.dumps(case["photo"]), encoding="utf-8")
    (pack / "voice_note.transcript.txt").write_text(case["voice"], encoding="utf-8")
    return pack


def main() -> int:
    cases = [json.loads(x) for x in (ROOT / "evals" / "golden_claims.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
    graph, costs, rows = build(), CostTracker.from_config(), []
    with tempfile.TemporaryDirectory() as tmp:
        for c in cases:
            t0 = time.perf_counter()
            r = run(materialise(c, Path(tmp)), graph)
            ms = (time.perf_counter() - t0) * 1000
            cost = costs.record_intake("eval", r)
            excl = sorted(f.clause for f in r.findings if f.effect == "excluded")
            rows.append({"id": c["id"], "expected": c["expected"]["route"], "got": r.route, "route_ok": r.route == c["expected"]["route"],
                         "citation_ok": excl == sorted(c["expected"]["exclusions"]),
                         "extraction_ok": (r.claim.estimate_usd, r.claim.policy_no) == (c["expected"]["estimate_usd"], c["expected"]["policy_no"]),
                         "fast_track_fp": r.route == "fast_track" and c["expected"]["route"] != "fast_track", "ms": round(ms, 1), "cost_usd": cost})
    n = len(rows)
    summary = {"cases": n, "route_accuracy": round(sum(r["route_ok"] for r in rows) / n, 3),
               "citation_accuracy": round(sum(r["citation_ok"] for r in rows) / n, 3),
               "extraction_accuracy": round(sum(r["extraction_ok"] for r in rows) / n, 3),
               "fast_track_false_positives": sum(r["fast_track_fp"] for r in rows),
               "avg_cost_usd_per_claim": round(sum(r["cost_usd"] for r in rows) / n, 4)}
    fails = [f"{k} {summary[k]} (needs {'<=' if k == 'fast_track_false_positives' else '>='} {v})" for k, v in THRESHOLDS.items()
             if (summary[k] > v if k == "fast_track_false_positives" else summary[k] < v)]
    for r in rows:
        if not (r["route_ok"] and r["citation_ok"] and r["extraction_ok"]):
            print(f"  MISS {r['id']}: expected {r['expected']}, got {r['got']}")
    print(json.dumps(summary))
    print("LAUNCH THRESHOLDS:", "PASS" if not fails else "FAIL -> " + "; ".join(fails))
    (ROOT / "evals" / "report.json").write_text(json.dumps({"summary": summary, "failed": fails, "rows": rows}, indent=1), encoding="utf-8")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
