"""sysutil: a small system utility CLI for support work.

  python sysutil.py disk [PATH]                 disk usage of the drive that holds PATH
  python sysutil.py largest PATH [-n 5]         largest files under PATH
  python sysutil.py dupes PATH                  duplicate files (same content) under PATH
  python sysutil.py env                         required environment variables from sysutil.toml
Add --json before the command for machine-readable output.
"""
from __future__ import annotations

import argparse
import hashlib
import heapq
import json
import logging
import os
import shutil
import sys
import tomllib
from collections import defaultdict
from pathlib import Path

from pydantic import BaseModel, Field

log = logging.getLogger("sysutil")


class Config(BaseModel):
    required_env: list[str] = Field(default_factory=list)
    skip_dirs: list[str] = Field(default_factory=lambda: [".git", ".venv", "node_modules", "__pycache__"])


def load_config(path: Path = Path("sysutil.toml")) -> Config:
    if path.exists():
        return Config(**tomllib.loads(path.read_text(encoding="utf-8")))
    log.warning("no %s, using defaults", path)
    return Config()


def walk_files(root: Path, skip: list[str]):
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in skip]
        for name in filenames:
            p = Path(dirpath) / name
            if p.is_file() and not p.is_symlink():
                yield p


def human(n: float) -> str:
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if n < 1024:
            return f"{n:.1f} {unit}"
        n /= 1024
    return f"{n:.1f} PB"


def cmd_disk(path: Path, cfg: Config) -> dict:
    u = shutil.disk_usage(path)
    return {"path": str(path), "total": u.total, "used": u.used, "free": u.free, "used_pct": round(u.used / u.total * 100, 1)}


def cmd_largest(path: Path, cfg: Config, n: int = 5) -> list[dict]:
    files = heapq.nlargest(n, walk_files(path, cfg.skip_dirs), key=lambda p: p.stat().st_size)
    return [{"file": p.relative_to(path).as_posix(), "bytes": p.stat().st_size} for p in files]


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def cmd_dupes(path: Path, cfg: Config) -> list[list[str]]:
    by_size: dict[int, list[Path]] = defaultdict(list)
    for p in walk_files(path, cfg.skip_dirs):          # cheap filter first: only same-size files can match
        by_size[p.stat().st_size].append(p)
    groups: dict[str, list[str]] = defaultdict(list)
    for same in (v for v in by_size.values() if len(v) > 1):
        for p in same:
            groups[sha256(p)].append(p.relative_to(path).as_posix())
    return sorted(sorted(g) for g in groups.values() if len(g) > 1)


def cmd_env(cfg: Config) -> dict:
    return {k: ("set" if os.getenv(k) else "MISSING") for k in cfg.required_env}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="sysutil", description="System utility CLI")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("-v", "--verbose", action="store_true")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("disk").add_argument("path", nargs="?", default=".")
    lg = sub.add_parser("largest"); lg.add_argument("path"); lg.add_argument("-n", type=int, default=5)
    sub.add_parser("dupes").add_argument("path")
    sub.add_parser("env")
    a = ap.parse_args(argv)
    logging.basicConfig(level=logging.DEBUG if a.verbose else logging.WARNING, format="%(levelname)s %(message)s")
    cfg = load_config()
    if a.cmd == "disk":
        out = cmd_disk(Path(a.path), cfg)
        text = f"{out['path']}: {human(out['used'])} used of {human(out['total'])} ({out['used_pct']}%), {human(out['free'])} free"
    elif a.cmd == "largest":
        out = cmd_largest(Path(a.path), cfg, a.n)
        text = "\n".join(f"{human(x['bytes']):>10}  {x['file']}" for x in out)
    elif a.cmd == "dupes":
        out = cmd_dupes(Path(a.path), cfg)
        text = "\n".join(" = ".join(g) for g in out) or "no duplicates"
    else:
        out = cmd_env(cfg)
        text = "\n".join(f"{k:<24}{v}" for k, v in out.items()) or "no required variables configured"
    print(json.dumps(out, indent=2) if a.json else text)
    return 1 if a.cmd == "env" and "MISSING" in out.values() else 0


if __name__ == "__main__":
    sys.exit(main())
