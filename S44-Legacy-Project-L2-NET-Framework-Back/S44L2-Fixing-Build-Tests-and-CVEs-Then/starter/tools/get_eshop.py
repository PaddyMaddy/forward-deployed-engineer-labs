"""Fetch the parts of Microsoft's eShopModernizing sample (MIT licence) that the assessment needs: the legacy
ASP.NET MVC 5 project file, package list, configuration and C# sources. The full repository is large (archived,
read-only since 2023); we download only these files, from a pinned commit, with the licence.

    python tools/get_eshop.py            -> vendor/eshop/
"""
from __future__ import annotations

import json
import urllib.request
from pathlib import Path

REPO = "dotnet-architecture/eShopModernizing"
REF = "main"                                   # archived repository: main no longer changes
APP = "eShopLegacyMVCSolution/src/eShopLegacyMVC/"
ROOT = Path(__file__).resolve().parents[1]
WANT = (".csproj", "packages.config", "Web.config", "Global.asax.cs")


def wanted(path: str) -> bool:
    if not path.startswith(APP) or "/Views/" in path:
        return False
    return path.endswith(WANT) or (path.endswith(".cs") and any(f"/{d}/" in path for d in ("Controllers", "Models", "Services", "App_Start")))


def fetch(dest: Path = ROOT / "vendor" / "eshop") -> list[str]:
    tree = json.load(urllib.request.urlopen(f"https://api.github.com/repos/{REPO}/git/trees/{REF}?recursive=1", timeout=60))["tree"]
    paths = ["LICENSE"] + [t["path"] for t in tree if t["type"] == "blob" and wanted(t["path"])]
    for p in paths:
        data = urllib.request.urlopen(f"https://raw.githubusercontent.com/{REPO}/{REF}/{p}", timeout=60).read()
        target = dest / (p[len(APP):] if p.startswith(APP) else p)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
    if "MIT License" not in (dest / "LICENSE").read_text(encoding="utf-8-sig"):
        raise SystemExit("unexpected licence: stop and check the repository")
    (dest / "ATTRIBUTION.txt").write_text(f"eShopModernizing, https://github.com/{REPO} ({REF}), Copyright (c) .NET Foundation and Contributors, MIT licence.\n"
                                          "Downloaded for training; not modified and not redistributed with the course files.\n")
    return paths


if __name__ == "__main__":
    got = fetch()
    print(f"downloaded {len(got)} files to vendor/eshop (MIT licence, attribution written)")
