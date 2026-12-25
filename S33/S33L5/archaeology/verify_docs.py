"""Check an AI-written explanation of legacy code against the source, claim by claim.

Each claim in the markdown is one bullet that cites lines, e.g.
  - Rejects the transaction with reason 102 when ... `ACCT-CREDIT-LIMIT` ... [CBTRN02C.cbl:407-412]
Every `identifier` and 'literal' or number in the claim must appear in the cited lines (+/- 2 lines).
Result per claim: VERIFIED, UNSUPPORTED (cited lines do not show it), BAD-CITATION (file or lines missing),
NO-CITATION (a claim with nothing to check, which is never accepted).

    python -m archaeology.verify_docs docs/CBTRN02C_ai_draft.md carddemo/app/cbl
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

CITE = re.compile(r"\[([\w.-]+):(\d+)(?:-(\d+))?\]")


def check(md: Path, src_dir: Path) -> list[tuple[str, str]]:
    results = []
    for line in md.read_text(encoding="utf-8").splitlines():
        if not line.lstrip().startswith("- "):
            continue
        claim = line.strip()[2:]
        cites = CITE.findall(claim)
        if not cites:
            results.append(("NO-CITATION", claim))
            continue
        evidence = ""
        bad = False
        for fname, a, b in cites:
            f = src_dir / fname
            if not f.exists():
                bad = True
                continue
            src = f.read_text(encoding="latin-1").splitlines()
            lo, hi = int(a), int(b or a)
            if hi > len(src) or lo < 1:
                bad = True
                continue
            evidence += "\n".join(src[max(0, lo - 3): hi + 2]).upper()
        if bad:
            results.append(("BAD-CITATION", claim))
            continue
        text = CITE.sub("", claim)
        needles = re.findall(r"`([^`]+)`", text) + re.findall(r"'([^']+)'", text) + re.findall(r"\breason (\d{3})\b", text)
        missing = [x for x in needles if x.upper() not in evidence]
        results.append(("VERIFIED" if needles and not missing else "UNSUPPORTED", claim + (f"  (not in cited lines: {missing})" if missing else "")))
    return results


if __name__ == "__main__":
    res = check(Path(sys.argv[1]), Path(sys.argv[2]))
    for status, claim in res:
        print(f"{status:<13} {claim[:150]}")
    print(f"\n{sum(s == 'VERIFIED' for s, _ in res)}/{len(res)} claims verified")
    sys.exit(0 if all(s == "VERIFIED" for s, _ in res) else 1)
