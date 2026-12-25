# Changes to these exercise files

- `COMMANDS.md`: `Run them from the top folder of these exercise files.` is now `Run them inside the final/ folder of these exercise files (cd final). The video runs them in bash (Ubuntu in WSL on Windows).`. The exercise top folder holds only starter/, final/, README.md and COMMANDS.md: transform/ is only in final/ (starter/ is the previous lecture's final and has no transform/).
- `COMMANDS.md`: corrected; the corrected file is in this folder.
- `COMMANDS.md`: `python transform/compare_impl.py --impl "transform-java=bash run_intcalc.sh"` is now `python transform/compare_impl.py --impl "transform-java=bash run_intcalc.sh"   # run_intcalc.sh is your own script; until it exists the row says DIFFERENT, exit code 127`. Not wrong: added a comment.
- `COMMANDS.md`: `pytest -q` is now `pytest -q   # fresh copy (no vendor/, no cobc): 18 passed, 2 skipped; with vendor/carddemo: 19 passed, 1 skipped; with vendor and cobc: 20 passed`.
