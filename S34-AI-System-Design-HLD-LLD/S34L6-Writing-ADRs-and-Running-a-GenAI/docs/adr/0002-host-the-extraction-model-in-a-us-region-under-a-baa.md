---
status: accepted
date: 2026-12-18
decision-makers: Jordan Lee (sample), Sam Carter (sample), Paddy (PaddyMaddy)
consulted: Jamie Foster (sample), Riley Bennett (sample), Casey Nguyen (sample)
informed: Alex Rivera (sample), Avery Collins (sample)
---

# Host the extraction model on a managed US-region endpoint under a BAA, with self-hosting as the fallback

## Context and Problem Statement

ClaimPilot sends the text of claim documents (PHI) to a language model. HIPAA requires a business associate
agreement (BAA) with any vendor that creates, receives or maintains PHI for CMH, and CMH policy (sample) requires that
PHI is stored and processed only in US regions (NFR-07). Where should the extraction model run?

## Decision Drivers

* HIPAA and data location: a signed BAA and US-only processing, written into the contract (NFR-07)
* Extraction quality on the 500-claim golden set (NFR-06: at least 97% critical-field accuracy)
* Run cost per claim (NFR-12: at most $0.05) and operating effort for a small CMH team
* Time to pilot (go-live planned Mar 22, 2027)

## Considered Options

* A: Managed model endpoint in a US region under a BAA (from a cloud provider, for the chosen model)
* B: Self-hosted open-weights model on GPU virtual machines in CMH's Azure tenant, East US
* C: On-premise GPU servers in CMH's data center, air-gapped
* D: Provider API without a BAA

## Decision Outcome

Chosen option: "A: Managed model endpoint in a US region under a BAA", because it scored highest (4.55 of 5, see
`review/adr0002_options.csv`): best extraction quality with no GPU operations, at a run cost far below NFR-12, while
meeting HIPAA and CMH policy **only if** the BAA is signed and US-only processing for the chosen model is confirmed in
writing. Option D is excluded by the HIPAA driver whatever its score.

Condition: CMH procurement (owner Riley Bennett, sample) obtains a signed BAA and written confirmation of US-only
processing and no training on CMH data **by Jan 15, 2027**. If not, we switch to option B for extraction (this ADR is
then superseded) and the plan slips about three weeks for GPU set-up and evals.

### Consequences

* Good, because no GPU capacity, patching or model serving to run at CMH
* Good, because model upgrades are a configuration change behind the eval gate (NFR-13)
* Bad, because ClaimPilot depends on the provider's regional capacity and deprecation schedule; model ids are pinned and
  a deprecation review is part of the quarterly operations review
* Bad, because the decision is conditional until the BAA is signed

### Confirmation

1. BAA and contract clause on processing location and data use signed before the pilot (checked at the go / no-go).
2. Cloud policy denies deployments outside US regions (checked by the architecture review).
3. The eval harness reports at least 97% critical-field accuracy for the pinned model before go-live.

## Pros and Cons of the Options

### A: Managed model endpoint in a US region under a BAA

* Good, because highest quality in the bake-off and lowest operating effort
* Good, because the model cost per claim is about $0.007 at current prices (see the business case)
* Bad, because it depends on a BAA and a processing commitment we must obtain in writing

### B: Self-hosted open-weights model in CMH's Azure tenant

* Good, because data location is fully under CMH's control
* Neutral, because quality was about 2 points lower on critical fields in the bake-off, which raises review volume
* Bad, because GPU virtual machines cost more than the managed endpoint at our volume and need MLOps skills CMH lacks

### C: On-premise GPU servers, air-gapped

* Good, because strongest isolation; meets the strictest policies
* Bad, because hardware lead time (12+ weeks) misses the pilot date, and capacity planning, patching and model updates all fall on CMH

### D: Provider API without a BAA

* Good, because simplest and fastest to start
* Bad, because sending PHI to a vendor without a BAA breaks HIPAA; not acceptable for production claims

## More Information

Weighted scoring: `review/adr0002_options.csv`, run `python tools/weighted_score.py review/adr0002_options.csv`.
Revisit when: the provider changes regional availability, a model is deprecated, or CMH policy changes.
