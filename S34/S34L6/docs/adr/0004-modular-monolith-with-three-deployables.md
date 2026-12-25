---
status: accepted
date: 2026-12-16
decision-makers: Paddy (PaddyMaddy), Riley Bennett (sample)
consulted: Casey Nguyen (sample)
informed: CMH architecture board (sample)
---

# Build a modular monolith with three deployables, not microservices

## Context and Problem Statement

The HLD has fourteen application and AI components. CMH's operations team is small, and the pilot must go live in
about three months. How many services should we deploy?

## Decision Drivers

* CMH team size: two engineers will own ClaimPilot after handover
* Independent scaling where load differs: the worker scales, the API does not
* Isolation of the only component that writes to CoreClaims

## Considered Options

* One deployable for everything
* Modular monolith with three deployables (`api`, `worker`, `adapters`), one code base with clear module boundaries
* Microservices: one service per component (about ten)

## Decision Outcome

Chosen option: "Modular monolith with three deployables", because it scales the worker separately and isolates the
adapters (with their own credentials) while keeping one repository, one pipeline and simple local runs.

### Consequences

* Good, because module boundaries (packages with interfaces) let us split a service out later without a rewrite
* Bad, because a bug in a shared module can affect all three deployables; contract tests guard the module interfaces

### Confirmation

An import-boundary check in CI (modules only import each other's public interfaces); quarterly review of whether any
module needs its own release cadence.

## Pros and Cons of the Options

### One deployable

* Good, because simplest
* Bad, because the worker cannot scale alone and CoreClaims credentials would be in the same process as the web UI

### Modular monolith, three deployables

* Good, because right-sized for the team and the load profile

### Microservices

* Good, because independent releases
* Bad, because ten pipelines, ten sets of alerts and distributed tracing across them for a two-person team

## More Information

Revisit when a second product team starts working on ClaimPilot, or phase 2 adds the policy Q&A service.
