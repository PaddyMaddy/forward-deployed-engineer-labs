---
status: accepted
date: 2027-04-05
decision-makers: Dr. Robin Hart (sample), Paddy (PaddyMaddy)
consulted: Sam Carter (sample)
informed: Adjudication team (sample)
---

# Answer "not found" unless every citation is verified

## Context and Problem Statement

A confident wrong limit can lead to a wrong payout. When may the assistant give an answer?

## Decision Drivers

* Safety: out-of-policy questions must get "not found" (NFR-03)
* Trust: claims examiners must be able to check the clause in one click

## Considered Options

* Answer only when every cited clause was retrieved and every quote matches the clause text; otherwise "not found"
* Let the model answer from general knowledge when no clause is found, with a warning

## Decision Outcome

Chosen option: "Answer only when every cited clause was retrieved and every quote matches the clause text", because
it turns hallucinated citations into a visible "not found" instead of a wrong answer.

### Consequences

* Good, because every answer can be traced to clause text
* Bad, because some answerable questions will get "not found" (tracked as the not-found rate)

### Confirmation

30 out-of-policy questions in the eval set must all return "not found".

## Pros and Cons of the Options

### Verified citations only

* Good, because safe and auditable

### General knowledge with a warning

* Bad, because warnings are ignored under time pressure
