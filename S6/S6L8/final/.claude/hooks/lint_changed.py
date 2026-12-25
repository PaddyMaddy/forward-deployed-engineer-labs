"""PostToolUse hook (Edit|Write): run ruff on the Python file that was just changed and tell the agent about problems.

Exit code 2 on PostToolUse cannot undo the edit; it feeds stderr back to the agent so it fixes the file next.
"""
import json
import shutil
import subprocess
import sys


def main() -> int:
    event = json.load(sys.stdin)
    path = event.get("tool_input", {}).get("file_path", "")
    if not path.endswith(".py") or shutil.which("ruff") is None:
        return 0
    r = subprocess.run(["ruff", "check", "--quiet", path], capture_output=True, text=True, check=False)
    if r.returncode:
        print(f"ruff found problems in {path}:\n{r.stdout.strip()}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
