---
name: release-notes
description: Write release notes for the triage library from the git history since the last tag. Use when the user asks for release notes, a changelog entry or "what changed since the last release".
allowed-tools: Bash(python .claude/skills/release-notes/scripts/release_notes.py *) Bash(git log *) Bash(git describe *)
---

# Release notes

1. Run `python .claude/skills/release-notes/scripts/release_notes.py` (add `--since <tag>` to choose the start).
2. The script groups Conventional Commits into Features, Fixes and Other changes. Do not invent entries.
3. Rewrite each bullet in plain words for service-desk readers (what changes for them), keep the ticket or PR number.
4. Show the result and ask before writing it into `CHANGELOG.md`.
