# Model answer

One way to solve the task at the end of the video. Try it yourself first, then compare.
To run it, copy the files of this folder over a copy of `final/`, then use the commands below.

## What changes
- `tools/assess_eshop.py`: one more entry in `PATTERNS`. The report picks it up by itself.
- `tests/fixtures/legacy-mvc/Controllers/HomeController.cs`: one call to `Server.MapPath`, so there is something to count.
- `tests/test_assessment.py`: expects exactly one hit.

```bash
pytest -q
```

## Two more lines for the review checklist
- [ ] Files and paths: no file name from a request reaches the file system unchecked (look the item up by its ID, as the legacy code did).
- [ ] The build and the advisory check ran after the agent's last change, and their output is attached to the review.
