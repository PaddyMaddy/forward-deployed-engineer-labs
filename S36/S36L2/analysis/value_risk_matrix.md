# Value vs risk: ClaimPilot candidate use cases (generated)

```mermaid
quadrantChart
    title ClaimPilot use cases: value vs risk
    x-axis Low risk --> High risk
    y-axis Low value --> High value
    quadrant-1 Strategic bet
    quadrant-2 Quick win
    quadrant-3 Fill-in
    quadrant-4 Avoid for now
    UC01: [0.30, 0.81]
    UC05: [0.40, 0.81]
    UC03: [0.20, 0.69]
    UC04: [0.30, 0.62]
    UC02: [0.50, 0.94]
    UC07: [0.05, 0.56]
    UC06: [0.25, 0.56]
    UC08: [0.75, 0.50]
    UC09: [0.75, 0.50]
    UC10: [0.95, 0.50]
```

| Order | Id | Use case | Value | Risk | Quadrant |
|---|---|---|---|---|---|
| 1 | UC01 | Classify documents and check completeness on arrival | 4.25 | 2.20 | quick win |
| 2 | UC05 | Register clean claims in CoreClaims via SOAP | 4.25 | 2.60 | quick win |
| 3 | UC03 | Validate member plan and coverage via PolicyAdmin | 3.75 | 1.80 | quick win |
| 4 | UC04 | Detect duplicate claims across email and fax | 3.50 | 2.20 | quick win |
| 5 | UC02 | Extract the 38 intake fields with confidence and source page | 4.75 | 3.00 | strategic bet |
| 6 | UC07 | Email the claimant the claim number at registration | 3.25 | 1.20 | fill-in |
| 7 | UC06 | Draft deficiency emails from approved templates | 3.25 | 2.00 | fill-in |
| 8 | UC08 | Suggest ICD-10 codes to claims examiners | 3.00 | 4.00 | avoid for now |
| 9 | UC09 | Score claims for fraud anomalies | 3.00 | 4.00 | avoid for now |
| 10 | UC10 | Decide claim settlement automatically | 3.00 | 4.80 | avoid for now |
