# Orchestrating Several Coding Agents on One Project: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Run the orchestration

```bash
python orchestrate.py
python orchestrate.py --with-rogue
python orchestrate.py --with-rogue --no-lanes
git -C work/triage worktree list
```

## 2. Worktrees by hand

```bash
git worktree add ../wt-priority -b agent/priority
cd ../wt-priority && claude
git worktree remove ../wt-priority
```

## 3. Test

```bash
pytest -q
```
