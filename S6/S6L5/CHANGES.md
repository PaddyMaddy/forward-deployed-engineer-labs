# Changes to these exercise files

- `orchestrate.py`: `shutil.rmtree(work)` is now `shutil.rmtree(work, onerror=_unlock)  # chmod the read-only git object files first`.
