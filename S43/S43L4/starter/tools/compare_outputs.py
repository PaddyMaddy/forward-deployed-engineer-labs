"""Compare two runs of the interest batch record by record, masking fields that legitimately differ (timestamps).

    python tools/compare_outputs.py out/legacy out/python
Exit code 1 on any difference. Used by the characterization tests, the parallel run and the AWS Transform comparison.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from service.records import parse  # noqa: E402

FILES = {"TRANOUT.dat": "TRAN", "ACCTOUT.dat": "ACCOUNT"}
MASK = {"proc_ts"}


def compare(a: Path, b: Path) -> list[str]:
    diffs = []
    for name, layout in FILES.items():
        la = (a / name).read_text(encoding="ascii").splitlines()
        lb = (b / name).read_text(encoding="ascii").splitlines()
        if len(la) != len(lb):
            diffs.append(f"{name}: {len(la)} records vs {len(lb)}")
        for i, (x, y) in enumerate(zip(la, lb), 1):
            ra, rb = parse(x, layout), parse(y, layout)
            for k in ra:
                if k not in MASK and ra[k] != rb[k]:
                    diffs.append(f"{name} record {i} field {k}: {ra[k]} != {rb[k]}")
    return diffs


if __name__ == "__main__":
    d = compare(Path(sys.argv[1]), Path(sys.argv[2]))
    print("\n".join(d) if d else f"IDENTICAL: {', '.join(FILES)} match field by field (masked: {', '.join(sorted(MASK))})")
    sys.exit(1 if d else 0)
