# Ship a Feature with a Coding Agent Under Human Review Gates: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Gates at the start

```bash
cd starter
python gates.py
```

## 2. Gates at the end

```bash
cd final
pytest -q
python gates.py
```

## 3. GitHub

```bash
gh pr create --fill
gh pr checks --watch
gh pr merge --squash --delete-branch
```
