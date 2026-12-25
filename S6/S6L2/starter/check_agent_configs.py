"""Check the agent configuration files before you start an agent: they must parse and keep the safe defaults.

Usage:  python check_agent_configs.py [folder]      (exit code 1 when a check fails)
"""
from __future__ import annotations

import json
import sys
import tomllib
from pathlib import Path

import yaml


def check(root: Path) -> list[tuple[str, bool, str]]:
    out: list[tuple[str, bool, str]] = []

    s = json.loads((root / ".claude/settings.json").read_text(encoding="utf-8"))
    perms = s.get("permissions", {})
    mode = perms.get("defaultMode", "default")
    out.append(("Claude Code: starts in a safe mode", mode in ("plan", "default", "acceptEdits"), f"defaultMode={mode}"))
    deny = perms.get("deny", [])
    out.append(("Claude Code: .env is denied", any(r.startswith("Read(./.env") for r in deny), f"{len(deny)} deny rules"))
    out.append(("Claude Code: push needs a human", any("git push" in r for r in perms.get("ask", []) + deny), "git push in ask/deny"))

    c = tomllib.loads((root / ".codex/config.toml").read_text(encoding="utf-8"))
    out.append(("Codex: sandbox is not full access", c.get("sandbox_mode") in ("read-only", "workspace-write"), f"sandbox_mode={c.get('sandbox_mode')}"))
    out.append(("Codex: asks before leaving the sandbox", c.get("approval_policy") == "on-request", f"approval_policy={c.get('approval_policy')}"))
    net = c.get("sandbox_workspace_write", {}).get("network_access", False)
    out.append(("Codex: no network in the sandbox", net is False, f"network_access={net}"))

    w = yaml.safe_load((root / ".github/workflows/copilot-setup-steps.yml").read_text(encoding="utf-8"))
    jobs = w.get("jobs", {})
    out.append(("Copilot: job is named copilot-setup-steps", "copilot-setup-steps" in jobs, ", ".join(jobs)))
    job = jobs.get("copilot-setup-steps", {})
    out.append(("Copilot: token is read-only", job.get("permissions", {}).get("contents") == "read", str(job.get("permissions"))))
    out.append(("Copilot: timeout at most 59 minutes", 0 < job.get("timeout-minutes", 59) <= 59, f"timeout-minutes={job.get('timeout-minutes', 59)}"))

    agents = root / "AGENTS.md"
    out.append(("AGENTS.md: has test command", agents.exists() and "pytest" in agents.read_text(encoding="utf-8"), "AGENTS.md"))
    return out


def main() -> int:
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    rows = check(root)
    for name, ok, detail in rows:
        print(f"{'PASS' if ok else 'FAIL'}  {name:45} {detail}")
    bad = sum(not ok for _, ok, _ in rows)
    print(f"{len(rows) - bad}/{len(rows)} checks passed")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
