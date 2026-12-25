"""check_hld.py: review an HLD file the way an architecture reviewer would, before anyone reads it.

Checks: required sections present; every NFR has a number in Target and something in "Verified by"; every NFR is traced
to at least one component; every component in the table appears in the Mermaid diagram (or is a cross-cutting SE/OB
item) and in the draw.io file (if given); no component id is used twice.
Usage:  python tools/check_hld.py hld/ClaimPilot_HLD.md [diagrams/claimpilot_hld.drawio]
"""
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

SECTIONS = ["Purpose and scope", "Business context", "Functional requirements", "Non-functional requirements",
            "Architecture overview", "Components", "AI layer", "Data layer", "Security", "Observability", "Deployment",
            "Risks and open decisions", "Traceability"]


def table_after(text, heading):
    """Rows (lists of cells) of the first Markdown table after a heading that contains `heading`."""
    m = re.search(r"^##+ .*" + re.escape(heading) + r".*$", text, re.M)
    if not m:
        return []
    rows, started = [], False
    for line in text[m.end():].splitlines():
        if line.startswith("|"):
            started = True
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if not set("".join(cells)) <= set("-: "):
                rows.append(cells)
        elif started:
            break
    return rows[1:]                                   # without the header row


def check(md_path, drawio_path=None):
    text = Path(md_path).read_text(encoding="utf-8")
    problems = [f"missing section: {s}" for s in SECTIONS if not re.search(r"^##+ \d*\.? ?" + re.escape(s), text, re.M)]
    nfrs = table_after(text, "Non-functional requirements")
    if not nfrs:
        problems.append("no NFR table")
    for row in nfrs:
        nid, target, verified = row[0], row[3] if len(row) > 3 else "", row[4] if len(row) > 4 else ""
        if not re.search(r"\d", target):
            problems.append(f"{nid}: target has no number ('{target or 'empty'}')")
        if not verified:
            problems.append(f"{nid}: no verification method")
    traced = {r[0] for r in table_after(text, "Traceability") if len(r) > 1 and r[1]}
    problems += [f"{r[0]}: not traced to a component" for r in nfrs if r[0] not in traced]
    comps = [r[0] for r in table_after(text, "Components")]
    problems += [f"component id used twice: {c}" for c in sorted({c for c in comps if comps.count(c) > 1})]
    mermaid = "\n".join(re.findall(r"```mermaid\n(.*?)```", text, re.S))
    for c in comps:
        if not c.startswith(("SE-", "OB-")) and c.replace("-", "") not in mermaid:
            problems.append(f"{c}: in the component table but not in the Mermaid diagram")
    if drawio_path:
        ids = {el.get("id") for el in ET.parse(drawio_path).getroot().iter("mxCell")}
        problems += [f"{c}: not in the draw.io diagram" for c in comps if c.replace("-", "") not in ids]
    return problems, f"{len(nfrs)} NFRs, {len(comps)} components, {len(traced)} NFRs traced"


if __name__ == "__main__":
    problems, summary = check(*sys.argv[1:3])
    print(("OK   " if not problems else "FAIL ") + summary)
    for p in problems:
        print("  -", p)
    sys.exit(1 if problems else 0)
