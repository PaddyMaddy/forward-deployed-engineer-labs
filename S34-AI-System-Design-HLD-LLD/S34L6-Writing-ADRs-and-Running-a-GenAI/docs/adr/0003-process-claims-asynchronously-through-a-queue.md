---
status: accepted
date: 2026-12-16
decision-makers: Paddy (PaddyMaddy), Riley Bennett (sample)
consulted: Casey Nguyen (sample)
informed: Alex Rivera (sample)
---

# Process claims asynchronously through a queue

## Context and Problem Statement

Extraction takes 20-60 seconds per claim, month-end volume is three times the daily average, and CoreClaims has
change windows and outages. Should intake call the steps synchronously, or decouple them with a queue?

## Decision Drivers

* Month-end peak of 400 claims per hour (NFR-04)
* CoreClaims outages must not lose or duplicate claims (failure F6)
* Simple operations for CMH's team

## Considered Options

* Synchronous calls from the ingestor through to registration
* Azure Service Bus queue between ingestion and processing, with dead-letter and parking queues
* A workflow engine (BPMN executed by an orchestration platform)

## Decision Outcome

Chosen option: "Azure Service Bus queue between ingestion and processing", because it absorbs peaks, gives retries and
a dead-letter queue for free, and needs no new platform at CMH.

### Consequences

* Good, because the ingestor returns at once (202) and workers scale with queue length
* Bad, because the system is eventually consistent; the dashboard must show "in progress" honestly
* Bad, because every consumer must be idempotent (claim id as the external reference in CoreClaims)

### Confirmation

Load test with 1,600 sample claims at 400 per hour before go-live; a CoreClaims outage drill shows no lost or duplicated claims.

## Pros and Cons of the Options

### Synchronous calls

* Good, because simple to trace
* Bad, because a slow model call or a CoreClaims outage blocks the ingestor and loses work at peaks

### Azure Service Bus queue

* Good, because retries, dead-lettering and back-pressure are built in
* Neutral, because it adds one managed service to monitor

### A workflow engine

* Good, because long-running human steps are visible as a process
* Bad, because a new platform for CMH to run, more than this scope needs today; revisit for phase 2

## More Information

See `diagrams/seq_coreclaims_unavailable.mmd` in the LLD.
