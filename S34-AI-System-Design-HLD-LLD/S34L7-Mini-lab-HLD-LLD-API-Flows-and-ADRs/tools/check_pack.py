"""check_pack.py: is a design pack complete and consistent? (HLD, LLD, OpenAPI, sequence diagram, ADRs)

Usage:  python tools/check_pack.py <pack folder>      (prints PACK OK, or the list of gaps)
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import adr_lint  # noqa: E402
import check_hld  # noqa: E402
from openapi_spec_validator import validate  # noqa: E402
from openapi_spec_validator.readers import read_from_filename  # noqa: E402

LLD_SECTIONS = ["API contracts", "Data model", "Sequence flows", "Agent boundaries", "Failure handling"]


def check(pack):
    pack = Path(pack)
    gaps = []
    hld_problems, hld_summary = check_hld.check(pack / "HLD.md")
    gaps += [f"HLD: {p}" for p in hld_problems]
    nfrs = int(hld_summary.split()[0])
    if nfrs < 6:
        gaps.append(f"HLD: only {nfrs} NFRs (need at least 6)")
    lld = (pack / "LLD.md").read_text(encoding="utf-8")
    gaps += [f"LLD: missing section '{s}'" for s in LLD_SECTIONS if f"## {s}" not in lld]
    failures = re.findall(r"^\| F\d+ \|", lld, re.M)
    if len(failures) < 5:
        gaps.append(f"LLD: {len(failures)} failure rows (need at least 5)")
    spec, _ = read_from_filename(str(pack / "api" / "policy-qa-openapi.yaml"))
    try:
        validate(spec)
    except Exception as e:                                       # noqa: BLE001
        gaps.append(f"OpenAPI: {str(e).splitlines()[0]}")
    ops = [op["operationId"] for p in spec.get("paths", {}).values() for op in p.values() if isinstance(op, dict) and "operationId" in op]
    if len(ops) < 4:
        gaps.append(f"OpenAPI: only {len(ops)} operations (need ask, clause, feedback, re-index)")
    seq = (pack / "diagrams" / "seq_ask.mmd").read_text(encoding="utf-8")
    gaps += [f"sequence: operationId {o} not used" for o in ops if o not in seq]
    adr_problems, n = adr_lint.lint(pack / "docs" / "adr")
    gaps += [f"ADR: {p}" for p in adr_problems]
    if n < 2:
        gaps.append(f"ADR: {n} decision record(s) (need at least 2)")
    return gaps


if __name__ == "__main__":
    gaps = check(sys.argv[1])
    print("PACK OK" if not gaps else f"{len(gaps)} gap(s):")
    for g in gaps:
        print("  -", g)
    sys.exit(1 if gaps else 0)
