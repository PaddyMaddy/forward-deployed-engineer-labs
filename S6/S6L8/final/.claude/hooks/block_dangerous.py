"""PreToolUse hook (Bash): block commands that can destroy work or leak data. Exit code 2 = blocked; stderr goes to the agent."""
import json
import re
import sys

RULES = [
    (r"\brm\s+-[a-z]*r[a-z]*f|\brm\s+-[a-z]*f[a-z]*r", "recursive force delete"),
    (r"\bgit\s+push\b.*(--force\b|-f\b)", "force push"),
    (r"\bgit\s+reset\s+--hard\b", "hard reset"),
    (r"\b(curl|wget)\b[^|]*\|\s*(ba|z)?sh\b", "piping a download into a shell"),
    (r"\bcat\b.*\.env\b", "printing a .env file"),
]


def check(command: str) -> str | None:
    for pattern, why in RULES:
        if re.search(pattern, command):
            return why
    return None


if __name__ == "__main__":
    event = json.load(sys.stdin)
    why = check(event.get("tool_input", {}).get("command", ""))
    if why:
        print(f"Blocked by project hook: {why}. Ask the human to run it if it is really needed.", file=sys.stderr)
        sys.exit(2)
    sys.exit(0)
