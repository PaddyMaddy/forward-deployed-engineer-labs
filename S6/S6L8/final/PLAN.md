# PLAN for SPEC-015 (written by the coding agent in plan mode)

Status: Approved by Paddy on 2026-11-26

1. Tests first in `tests/test_routing.py`, one test per REQ, marked `@pytest.mark.req`.
2. New module `triage/routing.py`: `GROUPS` table, frozen dataclass `Route`, pure function `route()` that calls
   `triage.rules.triage()`.
3. No change to `triage/rules.py`. No new dependencies.
4. Add an "Unreleased" entry to CHANGELOG.md naming SPEC-015.
5. Run `python gates.py`; open the pull request only when every local gate passes.
