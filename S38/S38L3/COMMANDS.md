# Backlog, User Stories and Scrum Ceremonies in Jira: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Check the backlog

```bash
python tools/backlog_lint.py backlog/claimpilot_backlog.csv
```

## 2. GitHub Projects (dry run)

The printed `gh project` commands need the project scope, and the number that `gh project create` prints (the script assumes 1).

```bash
gh auth refresh -s project
python github/backlog_to_gh.py backlog/claimpilot_backlog.csv paddymaddy/claimpilot paddymaddy
```

## 3. Sprint metrics

```bash
python tools/sprint_metrics.py data/sprint1_export.csv data/sprint1.json reports/sprint1_report.md
```

## 4. Tests

```bash
pytest -q
```
