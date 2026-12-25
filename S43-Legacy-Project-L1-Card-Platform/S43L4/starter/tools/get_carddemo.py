"""Download the open-source AWS CardDemo mainframe application (Apache-2.0) into vendor/carddemo.

    python tools/get_carddemo.py                 # pinned commit used in this course
    python tools/get_carddemo.py --ref main      # newest version
CardDemo is NOT copied into these exercise files: it is fetched from its official repository, with its licence,
so you always work with the real thing. vendor/ is ignored by Git (see .gitignore).
"""
from __future__ import annotations

import argparse
import io
import shutil
import urllib.request
import zipfile
from pathlib import Path

REPO = "https://github.com/aws-samples/aws-mainframe-modernization-carddemo"
PINNED = "59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e"          # main on 2025-10-16, checked 2026-11-30
ROOT = Path(__file__).resolve().parents[1]


def fetch(ref: str, dest: Path) -> Path:
    url = f"{REPO}/archive/{ref}.zip"
    print(f"downloading {url}")
    data = urllib.request.urlopen(url, timeout=120).read()
    if dest.exists():
        shutil.rmtree(dest)
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        top = z.namelist()[0].split("/")[0]
        z.extractall(dest.parent)
    (dest.parent / top).rename(dest)
    lic = (dest / "LICENSE").read_text(encoding="utf-8")
    if "Apache License" not in lic or "Version 2.0" not in lic:
        raise SystemExit("unexpected licence file: stop and check the repository")
    (dest / "ATTRIBUTION.txt").write_text(
        f"AWS CardDemo, {REPO} (ref {ref}).\nCopyright Amazon.com, Inc. or its affiliates. Licensed under the Apache License 2.0 (see LICENSE).\n"
        "Downloaded for training; not modified and not redistributed with the course files.\n", encoding="utf-8")
    return dest


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--ref", default=PINNED)
    ap.add_argument("--dest", default=str(ROOT / "vendor" / "carddemo"))
    d = fetch(ap.parse_args().ref, Path(ap.parse_args().dest))
    print(f"CardDemo ready in {d.relative_to(ROOT) if d.is_relative_to(ROOT) else d} (Apache-2.0, attribution written)")
