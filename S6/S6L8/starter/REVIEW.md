# How to review a change in this repository (read by human and AI reviewers)

1. Spec first: every behavior change must trace to a REQ-n in SPEC.md. Code doing more than the spec is a finding.
2. Tests: each REQ-n has a test marked `@pytest.mark.req("REQ-n")`; edge cases (weekends, time zones) are covered.
3. Dates and times: timezone-aware only; no `datetime.now()` without a zone; business days skip Saturday and Sunday.
4. Safety: no secrets, no new dependencies, no network calls in library code.
5. Say which findings block the merge. Style nits never block.
