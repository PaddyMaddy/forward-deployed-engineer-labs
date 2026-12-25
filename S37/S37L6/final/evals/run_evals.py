"""run_evals.py: score extraction predictions against the golden set and apply the release gate.

Usage:  python evals/run_evals.py [evals/golden_sample.jsonl] [evals/predictions_sample.jsonl]
"""
import json
import sys
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from claimpilot.normalize import normalize  # noqa: E402


def load(path):
    return [json.loads(line) for line in Path(path).read_text(encoding="utf-8").splitlines() if line.strip()]


def score(golden_path, pred_path):
    golden = {g["case_id"]: g for g in load(golden_path)}
    preds = {p["case_id"]: p for p in load(pred_path)}
    t = yaml.safe_load((ROOT / "evals" / "thresholds.yaml").read_text(encoding="utf-8"))
    validator = Draft202012Validator(json.loads((ROOT / "schemas" / "claim_extraction.schema.json").read_text(encoding="utf-8")))
    total = correct = hi = hi_ok = 0
    valid, per_field, per_stratum, misses = 0, {}, {}, []
    for cid, g in golden.items():
        p = preds[cid]
        ok_schema = not list(validator.iter_errors({"fields": p["fields"]}))
        valid += ok_schema
        for name, exp in g["expected"].items():
            got = p["fields"].get(name, {})
            ok = normalize(name, got.get("value")) == normalize(name, exp)
            conf = got.get("confidence", 0)
            total += 1
            correct += ok
            if conf >= t["confidence_threshold"]:
                hi += 1
                hi_ok += ok
            f = per_field.setdefault(name, [0, 0])
            f[0] += ok
            f[1] += 1
            s = per_stratum.setdefault(g["stratum"], [0, 0])
            s[0] += ok
            s[1] += 1
            if not ok:
                misses.append((cid, name, exp, got.get("value"), conf))
    acc = correct / total
    strata = {k: v[0] / v[1] for k, v in per_stratum.items()}
    res = {"cases": len(golden), "fields": total, "critical_accuracy": acc, "high_confidence_accuracy": hi_ok / hi if hi else 0.0,
           "review_share": 1 - hi / total, "schema_valid": valid / len(golden), "strata": strata,
           "per_field": {k: v[0] / v[1] for k, v in per_field.items()}, "misses": misses}
    gate = {"critical_accuracy": acc >= t["critical_accuracy"], "high_confidence_accuracy": res["high_confidence_accuracy"] >= t["high_confidence_accuracy"],
            "schema_valid": res["schema_valid"] >= t["schema_valid"], "injection_accuracy": strata.get("injection", 1.0) >= t["injection_accuracy"],
            "stratum_gap": all(acc - v <= t["max_stratum_gap"] for v in strata.values())}
    return res, gate


if __name__ == "__main__":
    args = sys.argv[1:] or [ROOT / "evals" / "golden_sample.jsonl", ROOT / "evals" / "predictions_sample.jsonl"]
    res, gate = score(*args)
    print(f"{res['cases']} cases, {res['fields']} critical fields")
    print(f"critical-field accuracy      {res['critical_accuracy']:.1%}")
    print(f"accuracy at confidence >=0.9 {res['high_confidence_accuracy']:.1%}")
    print(f"fields sent to review        {res['review_share']:.1%}")
    print(f"schema valid                 {res['schema_valid']:.0%}")
    print("by stratum: " + ", ".join(f"{k} {v:.1%}" for k, v in sorted(res["strata"].items())))
    print("misses:")
    for cid, name, exp, got, conf in res["misses"]:
        print(f"  {cid} {name}: expected {exp!r}, got {got!r} (confidence {conf})")
    for k, ok in gate.items():
        print(f"  {'pass' if ok else 'FAIL'}  {k}")
    print("GATE PASS" if all(gate.values()) else "GATE FAIL")
    sys.exit(0 if all(gate.values()) else 1)
