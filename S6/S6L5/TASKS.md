# Task board: triage v0.2 (one lane per agent, no shared files)

| Task | Agent | Lane (only these files) | Branch / worktree | Status |
|---|---|---|---|---|
| priority | Claude Code, implementer subagent | triage/rules.py, tests/test_rules.py | agent/priority | ready |
| export | Codex CLI | triage/export.py, tests/test_export.py | agent/export | ready |
| docs | Copilot cloud agent | README.md | agent/docs | ready |

Rules for every agent (also in AGENTS.md): work only in your lane, run `pytest -q` in your worktree, never merge.
A human (or `orchestrate.py`) checks the lane, runs the tests and merges in the order above.
