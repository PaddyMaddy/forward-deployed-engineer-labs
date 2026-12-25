# Writing ADRs and Running a GenAI Architecture Review: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Score the options

```bash
python tools/weighted_score.py review/adr0002_options.csv
```

## 2. Lint and index the ADRs

```bash
python tools/adr_lint.py docs/adr
python tools/adr_index.py docs/adr
```

## 3. Tests

```bash
pytest -q
```
