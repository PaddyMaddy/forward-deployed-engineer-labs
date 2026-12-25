# Support procedures (draft from the deployment sprint; becomes the runbook later in the course)

| Signal (from telemetry) | Threshold | First action | Escalate to |
|---|---|---|---|
| `claim.routed` review_rate | above 50% for 1 hour | Check `claim.extracted` low_confidence counts; compare with yesterday | Lead FDE |
| `coreclaims.failed` | any | Check CoreClaims status page; claims stay in review with reason registration_failed | CMH IT Applications (ServiceNow) |
| No `claim.routed` events | 20 minutes in business hours | Check the mailbox poller and the queue | ClaimPilot on-call |
| p95 duration | above 120 s for 15 minutes | Check the model endpoint latency; switch escalation off if it is the cause | Lead FDE |

Kill switch: set `INTAKE_MODE=manual` (admin role) - every claim goes to the manual queue; nothing registers automatically.
