"""Restore the knowledge-base index from the newest backup whose SHA-256 matches backups/MANIFEST.json.

    python restore_index.py
A backup that fails its checksum is skipped, never restored (that is what the manifest is for).
"""
from __future__ import annotations

import hashlib
import json
import shutil
from pathlib import Path

HERE = Path(__file__).parent


def restore(index: Path = HERE / "index" / "kb-index.jsonl", backups: Path = HERE / "backups") -> Path:
    manifest = json.loads((backups / "MANIFEST.json").read_text())
    for name in sorted(manifest, reverse=True):                      # newest first (timestamped names)
        f = backups / name
        digest = hashlib.sha256(f.read_bytes()).hexdigest() if f.exists() else "missing"
        if digest != manifest[name]:
            print(f"skip {name}: checksum mismatch ({digest[:12]} != {manifest[name][:12]})")
            continue
        tmp = index.with_suffix(".restoring")
        shutil.copyfile(f, tmp)
        tmp.replace(index)                                           # atomic swap
        print(f"restored {name} -> {index.parent.name}/{index.name} ({len(index.read_text().splitlines())} articles)")
        return f
    raise SystemExit("no valid backup found: rebuild the index from the knowledge-base source")


if __name__ == "__main__":
    restore()
