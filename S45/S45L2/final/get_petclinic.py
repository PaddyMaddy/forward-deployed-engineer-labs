"""Download the legacy app used in this engagement: Spring PetClinic at the last commit that ran on Java 8
(Spring Boot 2.7.3, 25 Oct 2022). We never ship its source: this script fetches it from the official repository,
checks it is exactly the expected tree, and turns it into a local git repo with one "legacy" commit.

    python get_petclinic.py            # zip download from GitHub (default)
    python get_petclinic.py --git      # or: git clone + checkout (needs git and network)

Spring PetClinic: Copyright the original author or authors, Apache License 2.0
(https://github.com/spring-projects/spring-petclinic, LICENSE.txt inside the download). See THIRD_PARTY_NOTICES.md.
Standard library only.
"""
from __future__ import annotations

import hashlib
import io
import os
import shutil
import stat
import subprocess
import sys
import urllib.request
import zipfile
from pathlib import Path

REPO = "https://github.com/spring-projects/spring-petclinic"
COMMIT = "9ecdc1111e3da388a750ace41a125287d9620534"
ZIP_URL = f"https://codeload.github.com/spring-projects/spring-petclinic/zip/{COMMIT}"
TREE_SHA256 = "aedce990e942c98a345dbdc2a1720ed7f482a2ca3a9df592cdb37dd057c3ac44"   # hash of every path + content, so a re-packed zip still verifies
FILES = 109
DEST = Path(__file__).resolve().parent / "petclinic"
GIT_ID = ["-c", "user.name=Paddy", "-c", "user.email=paddy@paddymaddy.com"]


def tree_hash(root: Path) -> tuple[str, int]:
    h, n = hashlib.sha256(), 0
    files = (x for x in root.rglob("*") if x.is_file() and ".git" not in x.relative_to(root).parts)
    for p in sorted(files, key=lambda x: x.relative_to(root).as_posix()):   # same order on every OS (Windows paths sort case-blind)
        h.update(p.relative_to(root).as_posix().encode() + b"\0" + p.read_bytes() + b"\0")
        n += 1
    return h.hexdigest(), n


def from_zip() -> None:
    print(f"downloading {ZIP_URL}")
    data = urllib.request.urlopen(ZIP_URL, timeout=120).read()
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        top = z.namelist()[0].split("/")[0]
        tmp = DEST.with_name("petclinic-download")
        shutil.rmtree(tmp, ignore_errors=True)
        z.extractall(tmp)
    (tmp / top).rename(DEST)
    shutil.rmtree(tmp)
    for script in ("mvnw", "gradlew"):          # zip files lose the executable bit
        if (DEST / script).exists():
            (DEST / script).chmod(0o755)


def from_git() -> None:
    subprocess.run(["git", "clone", "-q", REPO + ".git", str(DEST)], check=True)
    subprocess.run(["git", "-C", str(DEST), "checkout", "-q", COMMIT], check=True)
    shutil.rmtree(DEST / ".git", onerror=lambda f, p, e: (os.chmod(p, stat.S_IWRITE), f(p)))   # git marks pack files read-only on Windows


def main(use_git: bool = False) -> None:
    if DEST.exists():
        sys.exit(f"{DEST.name}/ already exists: delete it to download again")
    from_git() if use_git else from_zip()
    digest, n = tree_hash(DEST)
    if (digest, n) != (TREE_SHA256, FILES):
        sys.exit(f"UNEXPECTED CONTENT: {n} files, tree sha256 {digest} (expected {FILES}, {TREE_SHA256})")
    print(f"verified: {n} files, tree sha256 {digest[:16]}... (commit {COMMIT[:7]})")
    subprocess.run(["git", "init", "-q", str(DEST)], check=True)
    subprocess.run(["git", "-C", str(DEST), "add", "-A"], check=True)
    subprocess.run(["git", "-C", str(DEST), *GIT_ID, "commit", "-qm", f"legacy: PetClinic {COMMIT[:7]} (Java 8, Spring Boot 2.7.3)"], check=True)
    print(f"ready: {DEST.name}/ (git repo, 1 commit). License: {DEST.name}/LICENSE.txt (Apache-2.0)")


if __name__ == "__main__":
    main("--git" in sys.argv)
