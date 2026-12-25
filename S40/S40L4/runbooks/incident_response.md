# Incident response: ClaimPilot

| Severity | Definition | Response | Update cadence | Example |
|---|---|---|---|---|
| Sev1 | Wrong money / member, data protection event, or intake stopped | 15 min, on-call + go-live lead | Every 30 min | Amounts registered wrong |
| Sev2 | Major degradation with workaround | 30 min | Every 2 h | CoreClaims registration failing; claims parked |
| Sev3 | Minor; users can work | Next business day | Daily | Dashboard number wrong |
| Sev4 | Cosmetic / question | Backlog | - | Label text |

Escalation: L1 CMH service desk (ServiceNow group "ClaimPilot") -> L2 CMH Claims Applications -> L3 PaddyMaddy on-call
(hypercare and retainer). Sev1 also: Alex Rivera (sample) and Sam Carter (sample) if data protection is involved.

Roles in an incident: incident lead (decides), communications (updates), scribe (timeline), fixers. One channel per incident.
After every Sev1/Sev2: blameless review within 5 working days with actions, owners and dates.
