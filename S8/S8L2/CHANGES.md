# Changes to these exercise files

- `formats.py`: `sorted(str(p.relative_to(root)) for p in root.rglob("*.parquet"))` is now `sorted(p.relative_to(root).as_posix() for p in root.rglob("*.parquet"))`.
