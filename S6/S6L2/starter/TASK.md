# Task given to every agent (same words, so the results can be compared)

Add a priority to the triage result.

- New function `prioritize(text, affected_users=1)` in `triage/rules.py` returning "P1".."P4":
  - P1: a safety word (smoke, swelling, burning smell, sparks), or an urgent word (down, outage, cannot work,
    data loss, security incident) AND 50 or more users affected
  - P2: an urgent word OR 50 or more users affected
  - P3: category access or payroll
  - P4: everything else
  - `affected_users` below 1 raises ValueError
- New frozen dataclass `Triage(category, priority)` and function `triage(text, affected_users=1)`.
- Do not change `categorize()`.
- Tests first, in `tests/test_rules.py`; finish with `pytest -q` green.
