# The Same Capability Through AWS Transform for Mainframe: Commands

Every command shown in the video, in order. Run them inside the `final/` folder of these exercise files (`cd final`):
`transform/` exists only in `final/`. The video runs them in bash (Ubuntu in WSL on Windows); they work the same on
macOS and Linux, and in Windows PowerShell except the GnuCOBOL row.

## 0. Setup (once)

```bash
cd final
python3 -m venv .venv && source .venv/bin/activate      # Windows PowerShell: python -m venv .venv; .venv\Scripts\activate
pip install -r requirements.txt
python tools/get_carddemo.py      # downloads AWS CardDemo (Apache-2.0, pinned commit) into vendor/carddemo
cobc --version                    # GnuCOBOL 3.x: without it, compare_impl.py shows no legacy-cobol row
```

## 1. Package

```bash
python transform/build_input_package.py
```

## 2. Upload (needs AWS; simulated in the video)

```bash
aws s3 cp out/transform/carddemo-intcalc-src.zip s3://<your-transform-input-bucket>/carddemo/
```

## 3. Compare

```bash
python transform/compare_impl.py
# two rows: legacy-cobol IDENTICAL 0 (needs cobc) and python-rebuild IDENTICAL 0

python transform/compare_impl.py --impl "transform-java=bash run_intcalc.sh"
# run_intcalc.sh is YOUR script that runs the generated Java on its runtime with the DD_ variables.
# Until you have written it, this third row says DIFFERENT with exit code 127 and
# "bash: run_intcalc.sh: No such file or directory": a run that fails never counts as a pass (as in the video).
```

## 4. Tests

```bash
pytest -q
# fresh copy (no vendor/, no cobc): 18 passed, 2 skipped (as in the video)
# with vendor/carddemo only:        19 passed, 1 skipped
# with vendor/carddemo and cobc:    20 passed
```
