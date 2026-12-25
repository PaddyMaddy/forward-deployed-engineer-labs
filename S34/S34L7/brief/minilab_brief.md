# Mini-lab brief: design the Policy Q&A assistant (ClaimPilot phase 2)

**Client:** Cascade Mutual Health (sample). **Your role:** lead FDE. **Time:** about 2 hours.

## The request
Dr. Robin Hart (sample), Director of Claims Adjudication: "My claims examiners spend 6-8 minutes per complex claim searching
plan documents and riders for deductibles, coinsurance, limits and exclusions. Can ClaimPilot answer their questions and
show the clause?"

Known facts (discovery notes, sample):
- 85 claims examiners; about 2,400 policy questions a day; 140 products, about 3,000 clauses, plus riders per group policy.
- Plan documents (Evidence of Coverage) are PDFs in the product library (SharePoint); riders are listed per policy in PolicyAdmin.
- PHI and processing stay in US regions under BAAs (same rule as ClaimPilot). Answers must cite clauses; a wrong limit can mean a wrong payout.
- Claims examiners sign in with Entra ID, as in ClaimPilot.

## What to produce (in `pack/`)
1. `HLD.md`: all 13 HLD sections, at least 6 measurable NFRs with a verification method, components, a Mermaid
   architecture diagram, NFR-to-component traceability.
2. `LLD.md`: API contracts, data model, sequence flows, agent boundaries, failure handling (at least 5 failures).
3. `api/policy-qa-openapi.yaml`: a valid OpenAPI 3.2 contract (ask a question, read a clause, give feedback, re-index).
4. `diagrams/seq_ask.mmd`: a sequence diagram that uses every operationId of your contract.
5. `docs/adr/`: at least two MADR decisions (for example: where the clause index lives; when to answer "not found").

## Check your work
`python tools/check_pack.py starter/pack` lists what is missing in the starter. Copy `starter/pack` to `my-pack`, work
there, and run `python tools/check_pack.py my-pack` until it prints `PACK OK`. Then compare with `final/pack`.
The checker only proves the pack is complete and consistent; the design judgment is yours.
