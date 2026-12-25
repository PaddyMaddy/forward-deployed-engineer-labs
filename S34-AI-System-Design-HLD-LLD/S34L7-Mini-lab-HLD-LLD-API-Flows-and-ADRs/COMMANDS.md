# HLD, LLD, API Flows and ADRs for an Enterprise AI Solution: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. See the gaps in the starter

```bash
python tools/check_pack.py starter/pack
```

## 2. Work in your own copy

```bash
cp -r starter/pack my-pack
python tools/check_pack.py my-pack
```

## 3. Compare with the reference and run the tests

```bash
python tools/check_pack.py final/pack
pytest -q
```
