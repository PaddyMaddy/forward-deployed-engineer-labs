---
status: accepted
date: 2026-12-14
decision-makers: Paddy (PaddyMaddy), Riley Bennett (sample)
consulted: Casey Nguyen (sample)
informed: CMH architecture board (sample)
---

# Record architecture decisions as MADR files in the repository

## Context and Problem Statement

ClaimPilot will be run by CMH's teams after PaddyMaddy leaves. Decisions made in meetings and chats get lost, and the
next team re-opens them. How do we record architecture decisions so they survive the handover?

## Decision Drivers

* Handover: CMH IT must understand why the system is built this way (handover)
* Reviews: the architecture board wants decisions it can review in one place
* Low ceremony: engineers must actually write them

## Considered Options

* MADR 4.0 Markdown files in `docs/adr/`, reviewed in pull requests
* Pages in the CMH wiki
* Decisions only in meeting minutes

## Decision Outcome

Chosen option: "MADR 4.0 Markdown files in `docs/adr/`, reviewed in pull requests", because they live and version with
the code, are reviewed like code and need no extra tool.

### Consequences

* Good, because every decision has a date, owners, options and consequences, and history is kept by Git
* Bad, because business readers need a rendered view; `tools/adr_index.py` builds the index page for the wiki

### Confirmation

`tools/adr_lint.py` runs in CI and fails a pull request with an ADR missing required sections.

## Pros and Cons of the Options

### MADR 4.0 Markdown files in `docs/adr/`

* Good, because versioned with the code
* Neutral, because it needs a short template walkthrough for the team

### Pages in the CMH wiki

* Good, because business readers already use the wiki
* Bad, because pages drift from the code and are not reviewed

### Decisions only in meeting minutes

* Bad, because nobody finds them later

## More Information

MADR: https://adr.github.io/madr/ (version 4.0.0). Superseded decisions stay in the folder with status
"superseded by ADR-NNNN".
