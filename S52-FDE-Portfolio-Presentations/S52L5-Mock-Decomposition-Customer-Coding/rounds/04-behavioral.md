# Mock round 4: behavioral (STAR stories)

## 1. A time you disagreed with a client
- **Situation:** the claims sponsor wanted the AI to auto-pay every claim under $10,000 from day one.
- **Task:** keep the project on time without accepting a control we could not defend.
- **Action:** showed the 20-case eval and two SIU examples; proposed $5,000 with a written review after 6 weeks.
- **Result:** sponsor agreed; no fast-track false positives in the pilot; limit reviewed with data in week 6.

## 2. A failure
- **Situation:** first shadow run of the claims facade showed 72% parity.
- **Task:** find out why before anyone suggested switching traffic.
- **Action:** read the parity examples, found one status code mapped wrongly, confirmed with the legacy team, added the
  mapping to code review.
- **Result:** 100% parity after the fix; the shadow-before-switch rule became a team standard.

## 3. Working with little information
- **Situation:** an IT-ops client had no ServiceNow test instance for two weeks.
- **Task:** keep building the agent team.
- **Action:** wrote a mock Table API with the same shapes, contract-tested it, swapped to the real instance later.
- **Result:** integration took one afternoon when access came.

## 4. Influencing without authority
- **Situation:** security wanted to block the A2A hand-off.
- **Task:** address the risk, not argue.
- **Action:** ran an OWASP agentic red-team, added an agent allowlist, approvals and reply validation, shared the report.
- **Result:** approved with two extra test cases they proposed.
