# An Architecture Talk and a Client Impact Demo: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Slides

```bash
npx @marp-team/marp-cli talk/architecture-talk.md --pdf
```

## 2. Impact demo

```bash
python demo/impact_calculator.py
cd demo; pytest -q    # Windows PowerShell 5.1 (no &&); in bash: cd demo && pytest -q
```
