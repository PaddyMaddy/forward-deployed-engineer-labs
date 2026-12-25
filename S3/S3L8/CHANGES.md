# Changes to these exercise files

- `sysutil.py`: `"file": str(p.relative_to(path))  and  groups[sha256(p)].append(str(p.relative_to(path)))` is now `"file": p.relative_to(path).as_posix()  and  groups[sha256(p)].append(p.relative_to(path).as_posix())`. On Windows str() of a relative path uses backslashes (a\report.csv), so `pytest -q` failed test_dupes_by_content (1 failed, 3 passed) and the largest/dupes output differed by OS. as_posix() gives the same forward-slash paths on every system; all 4 tests pass.
