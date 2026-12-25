# Running Coding Agents in Terminal, IDE, Cloud and GitHub: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Check the project and the agent settings

```bash
cd starter
pytest -q
python check_agent_configs.py
```

## 2. Claude Code (terminal)

```bash
npm install -g @anthropic-ai/claude-code
claude
# Shift+Tab: plan mode; /model: choose model and effort; paste TASK.md
```

## 3. OpenAI Codex CLI

```bash
npm install -g @openai/codex
codex
# /permissions, /model; paste TASK.md
codex exec "$(cat TASK.md)"   # non-interactive run
```

## 4. Check the result

```bash
cd ../final
pytest -q tests/test_rules.py
pytest -q tests/test_agent_configs.py   # the two tests of the settings checker
```

## Corrections (use these instead)

These replace the matching commands above, for Windows PowerShell and for the current tool versions.

- Instead of `codex`: codex --no-daemon.
