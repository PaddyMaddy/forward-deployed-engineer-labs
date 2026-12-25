"""Build the source package for an AWS Transform for mainframe job: the interest program, its copybooks and its JCL,
taken from the downloaded CardDemo, plus a manifest. Upload the zip to the S3 location the job reads from.

    python transform/build_input_package.py
    aws s3 cp out/transform/carddemo-intcalc-src.zip s3://<your-transform-input-bucket>/carddemo/   (needs an AWS account)
"""
from __future__ import annotations

import hashlib
import json
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / "vendor" / "carddemo" / "app"
FILES = ["cbl/CBACT04C.cbl", "cpy/CVACT01Y.cpy", "cpy/CVACT03Y.cpy", "cpy/CVTRA01Y.cpy", "cpy/CVTRA02Y.cpy", "cpy/CVTRA05Y.cpy", "jcl/INTCALC.jcl"]


def build(dest: Path = ROOT / "out" / "transform" / "carddemo-intcalc-src.zip") -> dict:
    if not APP.exists():
        raise SystemExit("run python tools/get_carddemo.py first")
    dest.parent.mkdir(parents=True, exist_ok=True)
    manifest = {"source": "AWS CardDemo (Apache-2.0)", "files": {}}
    with zipfile.ZipFile(dest, "w", zipfile.ZIP_DEFLATED) as z:
        for f in FILES:
            data = (APP / f).read_bytes()
            z.writestr(f, data)
            manifest["files"][f] = {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()[:16]}
        z.writestr("MANIFEST.json", json.dumps(manifest, indent=1))
    return manifest


if __name__ == "__main__":
    m = build()
    for f, info in m["files"].items():
        print(f"{f:<22}{info['bytes']:>7} bytes  sha256 {info['sha256']}")
    print("package: out/transform/carddemo-intcalc-src.zip")
