"""Print the version of every tool in the FDE lab and flag anything missing or too old.

Usage:  python check_toolchain.py          (exit code 0 = all required tools OK)
"""
from __future__ import annotations

import re
import shutil
import subprocess
import sys

# name, command, minimum version, required?
TOOLS = [
    ("Python", [sys.executable, "--version"], (3, 13), True),
    ("uv", ["uv", "--version"], (0, 9), True),
    ("Git", ["git", "--version"], (2, 45), True),
    ("Node.js", ["node", "--version"], (22, 0), True),
    ("npm", ["npm", "--version"], (10, 0), True),
    ("Docker", ["docker", "--version"], (27, 0), True),
    ("Docker Compose", ["docker", "compose", "version"], (2, 30), True),
    ("VS Code", ["code", "--version"], (1, 100), False),
    ("Ollama", ["ollama", "--version"], (0, 12), False),
]


def parse_version(text: str) -> tuple[int, ...] | None:
    m = re.search(r"(\d+)\.(\d+)(?:\.(\d+))?", text)
    return tuple(int(x) for x in m.groups() if x is not None) if m else None


def probe(cmd: list[str]) -> str | None:
    exe = cmd[0] if cmd[0] == sys.executable else shutil.which(cmd[0])
    if exe is None:
        return None
    try:
        # run the resolved path: on Windows npm and code are .cmd files that a bare name cannot start
        out = subprocess.run([exe, *cmd[1:]], capture_output=True, text=True, timeout=20)
    except (OSError, subprocess.TimeoutExpired):
        return None
    text = (out.stdout or out.stderr).strip().splitlines()
    return text[0] if text else None


def main() -> int:
    failed = 0
    print(f"{'Tool':<16}{'Found':<34}{'Minimum':<10}Status")
    print("-" * 70)
    for name, cmd, minimum, required in TOOLS:
        line = probe(cmd)
        ver = parse_version(line) if line else None
        need = ".".join(map(str, minimum))
        if ver is None:
            status = "MISSING" if required else "optional, not found"
            failed += required
        elif ver < minimum:
            status = "TOO OLD"
            failed += required
        else:
            status = "OK"
        shown = ".".join(map(str, ver)) if ver else "-"
        print(f"{name:<16}{shown:<34}{need:<10}{status}")
    print("-" * 70)
    print("All required tools OK" if not failed else f"{failed} required tool(s) need attention")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
