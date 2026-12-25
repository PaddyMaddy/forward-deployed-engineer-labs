# Orchestrating Several Coding Agents on One Project: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match AGENTS.md, MCP, Claude Code skills/subagents/hooks as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Coordinate several coding agents on one codebase: lanes, worktrees, tests per task and a controlled merge.

## What's inside
| Folder / file | What it is |
|---|---|
| `base/` | The project all agents start from |
| `agent-output/` | The diff each agent produced for its task (so the orchestration runs without agent accounts) |
| `tasks.json / TASKS.md` | Tasks, agents and lanes |
| `.claude/agents/implementer.md` | Subagent that works in its own worktree |
| `orchestrate.py` | Worktrees, lane check, tests and ordered merge |
| `test_orchestrate.py` | Tests for the orchestrator |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "AGENTS.md Memory, MCP Tools and Reusable Skills"
- The lecture "Branches, Merge vs Rebase, Pull Requests, Reviews and Releases" (branches and merges)

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).
4. Git must be installed (`git --version`).

## Steps (same order as the video)
1. Read the task board.
2. Run the three tasks with your agents (or use the diffs in agent-output/).
3. Run `python orchestrate.py`.
4. Add the rogue task, with and without the lane check.
5. Run the tests.

## Expected output
```
task      | agent                                | tests in worktree  | result
priority  | Claude Code (implementer subagent)   | 13 passed in 0.02s | merged
export    | Codex CLI                            | 6 passed in 0.01s  | merged
docs      | Copilot cloud agent                  | 5 passed in 0.01s  | merged
integration branch: 14 passed in 0.02s
*   1109636 Merge agent/docs
|\
| * aa56c03 feat(docs): Usage and development sections in the README
* |   8357a3b Merge agent/export
|\ \
| * | b0eeafb feat(export): CSV export of tickets with their category
| |/
* |   d59da79 Merge agent/priority
|\ \
| |/
|/|
| * 81b50a2 feat(priority): Add prioritize() and triage() as described in TASK.md
|/
* 7d31c93 chore: base project

(with --with-rogue)
rogue     | an agent without a lane check        | 5 passed in 0.01s  | blocked: outside lane README.md
(with --with-rogue --no-lanes)
rogue     | an agent without a lane check        | 5 passed in 0.01s  | conflict in README.md (left for a human)
```

## Troubleshooting
- fatal: '<branch>' is already checked out -> A branch can be checked out in one worktree only; use a new branch per task
- Commit hashes differ from the video -> They always do: hashes depend on time and author
- work/ already exists -> orchestrate.py deletes and rebuilds it on every run

## Try it yourself
- Give two tasks overlapping lanes on purpose and decide the merge order.
- Add a fourth task that depends on priority (it must merge after it).

## What this lab covers
Coordinate several coding agents on one codebase: lanes, worktrees, tests per task and a controlled merge.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Run the orchestration
2. Worktrees by hand
3. Test

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- A step that needs an account, a paid resource, a live service or other people that are not part of the exercise files

See `CHANGES.md` for what was corrected compared with the first version of these files.
