---
status: accepted
date: 2026-12-16
decision-makers: Alex Rivera (sample), Paddy (PaddyMaddy)
consulted: Dr. Robin Hart (sample), Sam Carter (sample)
informed: Jordan Lee (sample)
---

# Let the model extract only; decide with deterministic rules

## Context and Problem Statement

A model could also judge coverage ("is this claim payable?"). Such decisions must be explainable to the claimant and
the regulator, and repeatable. Which decisions may the model make?

## Decision Drivers

* Explainability and auditability (NFR-10)
* Repeatability: the same claim gives the same routing every time
* Prompt-injection resistance (SE-04)

## Considered Options

* Model extracts fields; versioned YAML rules decide routing (BR-01..BR-14)
* Model extracts and also decides routing and coverage

## Decision Outcome

Chosen option: "Model extracts fields; versioned YAML rules decide routing", because every routing decision can be
explained by a rule id and rules can be tested and reviewed by the business.

### Consequences

* Good, because business users read and approve the rules; each change is versioned and tested
* Bad, because some judgment calls still go to people (that is intended)

### Confirmation

Every validation row stores `rule_id` and `rules_version`; rule unit tests run in CI.

## Pros and Cons of the Options

### Model extracts, rules decide

* Good, because explainable, testable, repeatable

### Model extracts and decides

* Good, because fewer rules to write
* Bad, because decisions vary between runs and cannot be explained clause by clause

## More Information

Coverage and claims adjudication stay with CMH's claims examiners (out of scope).
