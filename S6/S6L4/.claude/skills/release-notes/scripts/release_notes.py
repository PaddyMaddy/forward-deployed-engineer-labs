"""Group Conventional Commit subjects since the last tag into release-note sections (used by the release-notes skill)."""
from __future__ import annotations

import argparse
import re
import subprocess

SECTIONS = {"feat": "Features", "fix": "Fixes"}
PATTERN = re.compile(r"^(?P<type>\w+)(\((?P<scope>[^)]+)\))?(?P<bang>!)?: (?P<subject>.+)$")


def git(*args: str) -> str:
    return subprocess.run(["git", *args], capture_output=True, text=True, check=True).stdout.strip()


def last_tag() -> str | None:
    try:
        return git("describe", "--tags", "--abbrev=0")
    except subprocess.CalledProcessError:
        return None


def notes(subjects: list[str], version: str) -> str:
    groups: dict[str, list[str]] = {"Breaking changes": [], "Features": [], "Fixes": [], "Other changes": []}
    for s in subjects:
        m = PATTERN.match(s)
        if not m:
            groups["Other changes"].append(s)
            continue
        scope = f"**{m['scope']}**: " if m["scope"] else ""
        line = f"{scope}{m['subject']}"
        if m["bang"]:
            groups["Breaking changes"].append(line)
        groups[SECTIONS.get(m["type"], "Other changes")].append(line)
    out = [f"## {version}"]
    for title, items in groups.items():
        if items:
            out += ["", f"### {title}", *[f"- {i}" for i in items]]
    return "\n".join(out)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--since", help="tag or commit to start from (default: last tag)")
    ap.add_argument("--version", default="Unreleased")
    a = ap.parse_args()
    start = a.since or last_tag()
    rng = f"{start}..HEAD" if start else "HEAD"
    subjects = [s for s in git("log", "--format=%s", "--no-merges", rng).splitlines() if s]
    print(notes(subjects, a.version))


if __name__ == "__main__":
    main()
