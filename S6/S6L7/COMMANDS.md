# Spec-First Development, AI Code Review and CI Automation: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Local checks

```bash
cd starter
pytest -q
python spec_trace.py
cd ../final
pytest -q
python spec_trace.py
ruff check .
```

## 2. GitHub (needs a repo and the ANTHROPIC_API_KEY secret)

```bash
gh secret set ANTHROPIC_API_KEY
git switch -c feat/sla-spec-014
git push -u origin feat/sla-spec-014
gh pr create --fill
gh pr checks --watch
```
