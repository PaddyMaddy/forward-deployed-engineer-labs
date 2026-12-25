"""PreToolUse hook (Edit|Write): refuse edits to secrets, workflows and lock files.

Claude Code sends the tool call as JSON on stdin. Printing a JSON decision with exit code 0 lets us explain the
refusal to the agent; the edit is blocked whatever the agent decided.
"""
import json
import sys
from fnmatch import fnmatch
from pathlib import PurePosixPath

PROTECTED = [".env", ".env.*", "secrets/*", ".github/workflows/*", "uv.lock", "*.pem", "*.key"]


def decide(event: dict) -> dict | None:
    path = event.get("tool_input", {}).get("file_path", "")
    root = event.get("cwd", "")
    rel = path[len(root):].lstrip("/\\") if root and path.startswith(root) else path
    rel = str(PurePosixPath(rel.replace("\\", "/")))
    for pattern in PROTECTED:
        if fnmatch(rel, pattern) or fnmatch(PurePosixPath(rel).name, pattern):
            return {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
                                           "permissionDecisionReason": f"{rel} is protected ({pattern}); ask a human to change it."}}
    return None


if __name__ == "__main__":
    decision = decide(json.load(sys.stdin))
    if decision:
        print(json.dumps(decision))
    sys.exit(0)
