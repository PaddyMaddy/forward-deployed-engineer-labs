# Defect severity and triage rules (UAT, ClaimPilot)

| Severity | Meaning | Examples | Rule for UAT exit |
|---|---|---|---|
| S1 Critical | Wrong money, wrong person, data loss or a security breach; no workaround | Wrong amount registered; claim registered to another member | Must be fixed and retested |
| S2 Major | A main flow fails or gives a wrong result; workaround is costly | Duplicate not detected; wrong page highlighted | Must be fixed and retested |
| S3 Minor | Works with a reasonable workaround | Email late; dashboard age wrong | At most 5 open, each with a workaround and the owner's agreement to defer |
| S4 Cosmetic | Appearance or text; no effect on results | Garbled non-critical text | May be deferred |

**Severity** is the impact on the business (set by the tester, confirmed in triage). **Priority** is the order of fixing
(set in triage by the product owner). Triage meets daily at 16:00 during UAT: Chris Walker (sample, chair), Paddy, Lena
(sample), Marcus (sample). Every defect leaves triage with an owner and a decision: fix now, fix in the next cycle, defer
(with workaround and owner sign-off), or reject (not a defect, with the reason).
