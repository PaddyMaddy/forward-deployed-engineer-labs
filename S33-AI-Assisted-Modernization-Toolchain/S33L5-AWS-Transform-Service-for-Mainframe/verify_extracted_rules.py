"""Check business rules extracted by an AI tool (AWS Transform for mainframe, a coding agent, ...) against the source.
Input: CSV with rule_id, statement, file, start, end. Identifiers in `backticks` and literals in 'quotes' inside the
statement must appear in the cited lines (the code archaeology verifier). Unverified rules go back to the tool or a person.

    python verify_extracted_rules.py samples/transform_rules_sample.csv carddemo/app/cbl
"""
from __future__ import annotations

import csv
import sys
import tempfile
from pathlib import Path

from archaeology.verify_docs import check


def verify(csv_path: Path, src: Path) -> list[tuple[str, str, str]]:
    rows = list(csv.DictReader(csv_path.open(encoding="utf-8")))
    md = Path(tempfile.mkdtemp()) / "rules.md"
    md.write_text("\n".join(f"- {r['statement']} [{r['file']}:{r['start']}-{r['end']}]" for r in rows))
    return [(r["rule_id"], s, c) for r, (s, c) in zip(rows, check(md, src))]


if __name__ == "__main__":
    res = verify(Path(sys.argv[1]), Path(sys.argv[2]))
    for rid, status, claim in res:
        print(f"{rid:<8} {status:<12} {claim[:110]}")
    ok = sum(s == "VERIFIED" for _, s, _ in res)
    print(f"{ok}/{len(res)} rules verified against the source")
    sys.exit(0 if ok == len(res) else 1)
