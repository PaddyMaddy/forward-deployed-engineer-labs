# Deployment sprint on site: Feb 22-26, 2027 (CMH head office, sample)

| Day | Plan | What happened (log) |
|---|---|---|
| Mon 22 | Access check (test tenant, PolicyAdmin, CoreClaims test); deploy the slice to CMH test | Graph permission scoped to the claims mailbox only after a 2-hour wait (D-02); slice deployed 16:10 |
| Tue 23 | Run 200 masked past claims; mid-sprint evals; fix the top miss | OCR letter-for-digit errors in amounts: extractor 1.1.0 (repair + low confidence), evals pass |
| Wed 24 | Security checkpoint; reviewers try the queue | **CR-004 arrives at 11:30** (watch-list hospitals); impact analysis 14:00; approved 16:30 with a swap |
| Thu 25 | Implement BR-16; tests; evals on the inbox + c09; load test 400 claims/hour | BR-16 merged 15:20; evals: no regression; load test passed (p95 74 s) |
| Fri 26 | Demo to CMH; feedback; retro; handover notes for UAT | Demo with real masked claims; 3 feedback items; UAT entry criteria agreed |
