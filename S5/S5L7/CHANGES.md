# Changes to these exercise files

- `COMMANDS.md`: `pytest -q -k golden -vv` is now `pytest -k query -vv`. With the client broken, '-k golden' selects only the golden regression test, which still passes (1 passed, 7 deselected), so it never shows the failing exact-query comparison the video describes; and -q cancels one -v, so pytest still truncates the diff ('use -vv to show').
