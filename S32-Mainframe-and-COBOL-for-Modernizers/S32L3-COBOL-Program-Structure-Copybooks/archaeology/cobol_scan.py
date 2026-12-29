"""Static analysis of a COBOL code base (fixed format): programs, copybooks, files, CICS and batch calls,
paragraphs and PERFORMs. Deterministic, so its findings can check what an AI assistant claims.

    python -m archaeology.cobol_scan carddemo/app --out out
"""
from __future__ import annotations

import json
import re
import sys
from collections import defaultdict
from dataclasses import asdict, dataclass, field
from pathlib import Path

COBOL_EXT = {".cbl", ".cob"}


def code_lines(path: Path):
    """Yield (line_no, code) for columns 8-72, skipping comment lines (* or / in column 7)."""
    for n, raw in enumerate(path.read_text(encoding="latin-1").splitlines(), 1):
        if len(raw) > 6 and raw[6] in "*/":
            continue
        yield n, raw[7:72] if len(raw) > 7 else ""


@dataclass
class Program:
    name: str
    file: str
    kind: str = "batch"                     # batch | cics
    lines: int = 0
    copybooks: list[str] = field(default_factory=list)
    calls: list[dict] = field(default_factory=list)          # {"to", "how", "line", "resolved_by"}
    files: list[dict] = field(default_factory=list)          # {"name", "how", "line"}
    paragraphs: list[str] = field(default_factory=list)
    performs: list[tuple[str, str]] = field(default_factory=list)


def statements(path: Path):
    """Join EXEC ... END-EXEC blocks into one statement; other lines pass through."""
    buf, start = [], 0
    for n, code in code_lines(path):
        if buf or re.search(r"\bEXEC\s+(CICS|SQL)\b", code):
            buf.append(code.strip())
            start = start or n
            if "END-EXEC" in code:
                yield start, " ".join(buf)
                buf, start = [], 0
            continue
        yield n, code


def scan_program(path: Path, cpy_dirs: list[Path]) -> Program:
    p = Program(name=path.stem.upper(), file=path.name)
    in_proc = False
    moves: dict[str, set[str]] = defaultdict(set)
    literals: set[str] = set()
    for n, s in statements(path):
        p.lines = max(p.lines, n)
        up = s.upper()
        if m := re.search(r"PROGRAM-ID\.\s+([\w-]+)", up):
            p.name = m.group(1)
        for m in re.finditer(r"'([A-Z0-9]{4,8})'", up):
            literals.add(m.group(1))
        if m := re.search(r"\bMOVE\s+'([\w-]+)'\s+TO\s+([\w-]+)", up):
            moves[m.group(2)].add(m.group(1))
        if m := re.search(r"\b([\w-]+)\s+PIC\s+X\(0?8\)\s+VALUE\s+'([\w-]+)'", up):
            moves[m.group(1)].add(m.group(2))
        if m := re.search(r"\bCOPY\s+([\w-]+)", up):
            p.copybooks.append(m.group(1))
        if m := re.search(r"\bSELECT\s+([\w-]+)\s+ASSIGN\s+TO\s+([\w-]+)", up):
            p.files.append({"name": m.group(2), "how": "SELECT " + m.group(1), "line": n})
        if m := re.search(r"\bCALL\s+'([\w-]+)'", up):
            p.calls.append({"to": m.group(1), "how": "CALL", "line": n, "resolved_by": "literal"})
        if "EXEC CICS" in up:
            p.kind = "cics"
            cmd = re.search(r"EXEC CICS\s+(\w+)", up).group(1)
            if cmd in ("XCTL", "LINK") and (m := re.search(r"PROGRAM\s*\(\s*('?[\w-]+'?(?:\([\w-]+\))?)\s*\)", up)):
                p.calls.append({"to": m.group(1).strip("' "), "how": cmd, "line": n, "resolved_by": "literal" if "'" in m.group(1) else "variable"})
            for kw in ("DATASET", "FILE"):
                if m := re.search(kw + r"\s*\(\s*([^)]+)\)", up):
                    p.files.append({"name": m.group(1).strip("' "), "how": "CICS " + cmd, "line": n})
        if re.match(r"\s*PROCEDURE\s+DIVISION", up):
            in_proc = True
            continue
        if in_proc and s[:1] not in (" ", "") and (m := re.match(r"([\w-]+)\.\s*$", s.strip())):
            p.paragraphs.append(m.group(1).upper())
        if in_proc and (m := re.search(r"\bPERFORM\s+([\w-]+)(?:\s+THRU\s+([\w-]+))?", up)):
            if m.group(1) not in ("UNTIL", "VARYING", "WITH", "TEST") and not m.group(1).isdigit():
                p.performs.append((p.paragraphs[-1] if p.paragraphs else "(main)", m.group(1)))
    for cb in p.copybooks:                                    # literals and VALUE clauses inside copybooks
        for d in cpy_dirs:
            f = next((x for x in d.glob("*") if x.stem.upper() == cb), None)
            if f:
                for _, s in code_lines(f):
                    literals.update(re.findall(r"VALUE\s+'([A-Z0-9]{4,8})'", s.upper()))
    p._literals, p._moves = literals, moves                   # used by resolve()
    return p


def resolve(programs: dict[str, Program]) -> None:
    """Turn variable XCTL/LINK targets into program names: first from MOVE 'X' TO var / VALUE 'X',
    then (table-driven menus) from literals in the program and its copybooks that are known program ids."""
    known = set(programs)
    for p in programs.values():
        out = []
        for c in p.calls:
            if c["resolved_by"] != "variable":
                out.append(c)
                continue
            var = c["to"].split("(")[0]
            hits = sorted(v for v in p._moves.get(var, ()) if v in known)
            how = "MOVE/VALUE"
            if not hits:
                hits, how = sorted(v for v in p._literals if v in known and v != p.name), "table literals (heuristic)"
            out += [{**c, "to": h, "resolved_by": how, "via": c["to"]} for h in hits] or [c]
        p.calls = out


def scan(root: Path) -> dict[str, Program]:
    cpy_dirs = [d for d in root.rglob("*") if d.is_dir() and d.name.lower().startswith("cpy")]
    progs = {}
    for f in sorted(root.rglob("*")):
        if f.suffix.lower() in COBOL_EXT and "/cbl" in f.as_posix().lower():
            p = scan_program(f, cpy_dirs)
            progs[p.name] = p
    resolve(progs)
    return progs


def mermaid(programs: dict[str, Program], only: set[str] | None = None) -> str:
    lines = ["flowchart LR"]
    for p in programs.values():
        for c in p.calls:
            if only and p.name not in only:
                continue
            style = "-->" if c["resolved_by"] in ("literal", "MOVE/VALUE") else "-.->"
            lines.append(f"  {p.name} {style}|{c['how']}| {c['to']}")
    return "\n".join(dict.fromkeys(lines))


def main(root: Path, out: Path) -> None:
    progs = scan(root)
    out.mkdir(parents=True, exist_ok=True)
    data = {k: {kk: vv for kk, vv in asdict(v).items()} for k, v in progs.items()}
    (out / "inventory.json").write_text(json.dumps(data, indent=1))
    (out / "callgraph.mmd").write_text(mermaid(progs))
    batch = [p for p in progs.values() if p.kind == "batch"]
    cics = [p for p in progs.values() if p.kind == "cics"]
    print(f"programs: {len(progs)} ({len(batch)} batch, {len(cics)} CICS), lines: {sum(p.lines for p in progs.values())}")
    cb = defaultdict(list)
    for p in progs.values():
        for c in p.copybooks:
            cb[c].append(p.name)
    print("most shared copybooks:", ", ".join(f"{k}({len(v)})" for k, v in sorted(cb.items(), key=lambda x: -len(x[1]))[:5]))
    edges = [(p.name, c) for p in progs.values() for c in p.calls]
    print(f"call edges: {len(edges)}  (literal {sum(c['resolved_by'] == 'literal' for _, c in edges)}, "
          f"MOVE/VALUE {sum(c['resolved_by'] == 'MOVE/VALUE' for _, c in edges)}, heuristic {sum('heuristic' in c['resolved_by'] for _, c in edges)})")
    for name in ("COSGN00C", "COMEN01C", "CBTRN02C"):
        if name in progs:
            p = progs[name]
            print(f"{name}: {p.kind}, {len(p.paragraphs)} paragraphs, calls -> {sorted({c['to'] for c in p.calls})}, files {sorted({f['name'] for f in p.files})}")
    print(f"written {out}/inventory.json and {out}/callgraph.mmd")


if __name__ == "__main__":
    args = sys.argv[1:]
    main(Path(args[0] if args else "carddemo/app"), Path(args[args.index("--out") + 1]) if "--out" in args else Path("out"))
