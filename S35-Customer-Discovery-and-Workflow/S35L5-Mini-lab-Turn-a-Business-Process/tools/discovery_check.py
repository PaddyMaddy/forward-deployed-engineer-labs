"""discovery_check.py: turn discovery notes into checked artefacts.

Reads <folder>/stakeholders.csv, nouns.csv, verbs.csv. Checks: influence/interest are H, M or L; every noun has a system of
record and an owner; every noun used by a verb exists; every noun is used by at least one verb (otherwise ask about it);
every verb has an actor and a source. Writes <folder>/glossary.md and <folder>/noun_verb_map.mmd (Mermaid), and prints
the stakeholder grid (manage closely / keep satisfied / keep informed / monitor) and the tacit rules found.
Usage:  python tools/discovery_check.py analysis
"""
import csv
import sys
from pathlib import Path

GRID = {("H", "H"): "manage closely", ("H", "M"): "keep satisfied", ("H", "L"): "keep satisfied",
        ("M", "H"): "keep informed", ("L", "H"): "keep informed", ("M", "M"): "keep informed",
        ("M", "L"): "monitor", ("L", "M"): "monitor", ("L", "L"): "monitor"}


def rows(path):
    with open(path, encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def node(name):
    return "N_" + "".join(ch if ch.isalnum() else "_" for ch in name)


def run(folder):
    folder = Path(folder)
    people, nouns, verbs = rows(folder / "stakeholders.csv"), rows(folder / "nouns.csv"), rows(folder / "verbs.csv")
    problems = []
    grid = {}
    for p in people:
        if p["influence"] not in "HML" or p["interest"] not in "HML" or not p["influence"] or not p["interest"]:
            problems.append(f"stakeholder {p['name']}: influence/interest must be H, M or L")
            continue
        grid.setdefault(GRID[(p["influence"], p["interest"])], []).append(p["name"])
    known = {n["noun"] for n in nouns}
    for n in nouns:
        problems += [f"noun {n['noun']}: no {k.replace('_', ' ')}" for k in ("system_of_record", "owner") if not n[k].strip()]
    used = set()
    for v in verbs:
        for n in [x.strip() for x in v["nouns"].split(";") if x.strip()]:
            used.add(n)
            if n not in known:
                problems.append(f"verb '{v['verb']}': noun '{n}' is not in nouns.csv")
        problems += [f"verb '{v['verb']}': no {k}" for k in ("actor", "source") if not v[k].strip()]
    problems += [f"noun {n}: no verb uses it (ask what happens to it)" for n in sorted(known - used)]
    tacit = [v for v in verbs if v["tacit_rule"].strip()]
    gl = ["# Domain glossary (generated from nouns.csv and verbs.csv)", "", "| Term | Meaning | System of record | Owner | Verbs |", "|---|---|---|---|---|"]
    for n in nouns:
        vs = ", ".join(sorted({v["verb"] for v in verbs if n["noun"] in [x.strip() for x in v["nouns"].split(";")]}))
        gl.append(f"| {n['noun']} | {n['definition']} | {n['system_of_record']} | {n['owner']} | {vs} |")
    (folder / "glossary.md").write_text("\n".join(gl) + "\n", encoding="utf-8")
    mm = ["flowchart LR"]
    actors = sorted({v["actor"] for v in verbs})
    mm += [f'  {node(a)}(["{a}"])' for a in actors]
    mm += [f'  {node(n["noun"])}["{n["noun"]}"]' for n in nouns]
    for v in verbs:
        for n in [x.strip() for x in v["nouns"].split(";") if x.strip() in known]:
            style = "-.->" if v["tacit_rule"].strip() else "-->"
            mm.append(f'  {node(v["actor"])} {style}|{v["verb"]}| {node(n)}')
    (folder / "noun_verb_map.mmd").write_text("\n".join(mm) + "\n", encoding="utf-8")
    return problems, grid, tacit, (len(people), len(nouns), len(verbs))


if __name__ == "__main__":
    problems, grid, tacit, counts = run(sys.argv[1] if len(sys.argv) > 1 else "analysis")
    print(f"{counts[0]} stakeholders, {counts[1]} nouns, {counts[2]} verbs")
    for quadrant in ("manage closely", "keep satisfied", "keep informed", "monitor"):
        print(f"  {quadrant:<15} {', '.join(grid.get(quadrant, []))}")
    print(f"{len(tacit)} tacit rules:")
    for v in tacit:
        print(f"  - {v['verb']} ({v['actor']}): {v['tacit_rule']}")
    print("wrote glossary.md and noun_verb_map.mmd" if not problems else f"{len(problems)} problem(s):")
    for p in problems:
        print("  -", p)
    sys.exit(1 if problems else 0)
