"""Package a mainframe code base for an AWS Transform for mainframe job: the folders it analyses (COBOL, copybooks,
JCL, BMS maps, CICS CSD, PROCs, control cards) in one zip, plus a manifest you keep to check what was analysed.

    python get_carddemo.py && python prepare_mainframe_input.py carddemo/app
"""
from __future__ import annotations

import hashlib
import json
import sys
import zipfile
from collections import Counter
from pathlib import Path

KEEP = {"cbl": "COBOL program", "cpy": "copybook", "jcl": "JCL", "bms": "BMS map", "csd": "CICS CSD", "proc": "JCL procedure", "ctl": "control cards"}


def main(root: Path, out: Path = Path("out/carddemo-transform-input.zip")) -> dict:
    out.parent.mkdir(exist_ok=True)
    files, kinds = [], Counter()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for d in sorted(p for p in root.iterdir() if p.is_dir() and p.name.lower() in KEEP):
            for f in sorted(x for x in d.rglob("*") if x.is_file()):
                rel = f.relative_to(root).as_posix()
                z.write(f, rel)
                kinds[KEEP[d.name.lower()]] += 1
                files.append({"path": rel, "kind": KEEP[d.name.lower()], "sha256": hashlib.sha256(f.read_bytes()).hexdigest()[:16], "bytes": f.stat().st_size})
    manifest = {"source": str(root), "files": len(files), "by_kind": dict(kinds), "zip": str(out), "items": files}
    out.with_suffix(".manifest.json").write_text(json.dumps(manifest, indent=1))
    print(f"{len(files)} files -> {out} ({out.stat().st_size // 1024} KB)")
    print("by kind: " + ", ".join(f"{k} {n}" for k, n in kinds.most_common()))
    print(f"manifest -> {out.with_suffix('.manifest.json')}")
    return manifest


if __name__ == "__main__":
    main(Path(sys.argv[1] if len(sys.argv) > 1 else "carddemo/app"))
