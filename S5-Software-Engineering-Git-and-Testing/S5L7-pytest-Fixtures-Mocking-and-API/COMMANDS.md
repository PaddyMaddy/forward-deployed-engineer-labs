# pytest Fixtures, Mocking and API Regression Tests: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Run

```bash
pytest -q tests/test_unit.py
pytest -q
# Use this instead: pytest -k query -vv (With the client broken, '-k golden' selects only the golden regression test, which still passes (1 passed, 7 deselected), so it never shows the failing exact-query comparison the video describes; and -q cancels one -v, so pytest still truncates the diff ('use -vv to show'))
# (bash form, not for Windows PowerShell) pytest -q -k golden -vv
```
