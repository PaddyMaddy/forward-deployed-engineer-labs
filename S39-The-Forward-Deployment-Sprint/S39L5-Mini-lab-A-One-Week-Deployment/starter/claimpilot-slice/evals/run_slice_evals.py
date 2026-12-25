"""run_slice_evals.py: mid-sprint evals for the slice: field accuracy and route accuracy on the golden inbox, with a gate.

Every change to the extractor, prompts, rules or model runs this before merge (CI job `evals`).
Usage:  python evals/run_slice_evals.py [path/to/extract.py]      (default: app/extract.py)
"""
import hashlib
import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from lab.wire import build  # noqa: E402

GATE = {"field_accuracy": 0.99, "route_accuracy": 1.0}


def load_extractor(path):
    name = "extract_under_test_" + hashlib.sha256(str(path).encode()).hexdigest()[:8]
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod                                  # dataclasses need the module registered
    spec.loader.exec_module(mod)
    return mod.RuleExtractor(), mod.VERSION


def run(extract_path=ROOT / "app" / "extract.py", golden_path=ROOT / "evals" / "golden_inbox.json"):
    extractor, version = load_extractor(extract_path)
    golden = json.loads(Path(golden_path).read_text(encoding="utf-8"))
    api, idp, pipeline, _ = build(extractor=extractor)
    token = {"Authorization": "Bearer " + idp.token(["claims.submit"])}
    fields_ok = fields_n = routes_ok = 0
    misses = []
    for name in sorted(golden):
        text = (ROOT / "data" / "inbox" / name).read_text(encoding="utf-8")
        body = api.post("/claims", json={"source_reference": name, "text": text}, headers=dict(token, **{"Idempotency-Key": hashlib.sha256(name.encode()).hexdigest()[:32]})).json()
        got = {r["field_name"]: r["value"] for r in pipeline.store.db.execute("SELECT field_name, value FROM extracted_fields WHERE claim_id = ?", (body["claim_id"],))}
        for k, exp in golden[name]["fields"].items():
            fields_n += 1
            fields_ok += got.get(k) == exp
            if got.get(k) != exp:
                misses.append(f"{name} {k}: expected {exp}, got {got.get(k)}")
        routes_ok += body["route"] == golden[name]["route"]
        if body["route"] != golden[name]["route"]:
            misses.append(f"{name} route: expected {golden[name]['route']}, got {body['route']}")
    res = {"extractor": version, "field_accuracy": round(fields_ok / fields_n, 3), "route_accuracy": round(routes_ok / len(golden), 3), "misses": misses}
    res["gate"] = all(res[k] >= v for k, v in GATE.items())
    return res


if __name__ == "__main__":
    r = run(*(sys.argv[1:2] or []))
    print(f"{r['extractor']}: field accuracy {r['field_accuracy']:.1%}, route accuracy {r['route_accuracy']:.1%}")
    for m in r["misses"]:
        print("  miss:", m)
    print("GATE PASS" if r["gate"] else "GATE FAIL")
    sys.exit(0 if r["gate"] else 1)
