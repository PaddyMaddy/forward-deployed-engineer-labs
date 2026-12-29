"""Download AWS CardDemo (Apache-2.0) at a pinned commit, so everyone analyses exactly the same source.

    python get_carddemo.py            # -> ./carddemo/ (about 13 MB)
"""
from __future__ import annotations

import io
import shutil
import sys
import urllib.request
import zipfile
from pathlib import Path

REPO = "aws-samples/aws-mainframe-modernization-carddemo"
COMMIT = "59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e"     # main on 2025-10-16; change only on purpose
URL = f"https://codeload.github.com/{REPO}/zip/{COMMIT}"


def main(dest: Path = Path("carddemo")) -> None:
    if (dest / "app" / "cbl").is_dir():
        print(f"{dest}/ already present")
        return
    print(f"downloading {REPO} @ {COMMIT[:7]} ...", flush=True)
    data = urllib.request.urlopen(URL, timeout=120).read()
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        root = z.namelist()[0].split("/")[0]
        z.extractall(dest.parent)
    shutil.move(str(dest.parent / root), dest)
    n = len(list((dest / "app" / "cbl").glob("*.[cC][bB][lL]")))
    print(f"ok: {n} COBOL programs in {dest}/app/cbl (license: {dest}/LICENSE)")


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else Path("carddemo"))
