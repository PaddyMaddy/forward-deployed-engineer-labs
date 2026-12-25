# Changes to these exercise files

- `formats.py`: `sorted(str(p.relative_to(root)) for p in root.rglob("*.parquet"))` is now `sorted(p.relative_to(root).as_posix() for p in root.rglob("*.parquet"))`.
- `COMMANDS.md`: `python formats.py (any script printing the polars table)` is now `set PYTHONUTF8=1 (or $env:PYTHONUTF8='1') before running`. On Windows the default console code page cp1252 raises UnicodeEncodeError printing the polars table borders; PYTHONUTF8=1 fixes it.
