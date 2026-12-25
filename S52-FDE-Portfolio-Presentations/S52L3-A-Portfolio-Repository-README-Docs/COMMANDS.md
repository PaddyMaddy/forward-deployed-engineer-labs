# A Portfolio Repository: README, Docs and Eval Reports: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Build and check

```bash
cd fde-portfolio
python tools/build_portfolio.py
pytest -q
```

## 2. Publish

```bash
git init -b main
git add .
git commit -m "Portfolio: four FDE projects"
gh repo create <you>/fde-portfolio --public --source . --push
```
