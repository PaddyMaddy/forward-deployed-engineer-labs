---
marp: true
theme: default
paginate: true
title: From 11 days to 1 hour - modernizing auto claims with AI
---

# From 11 days to 1 hour
## Modernizing auto claims with AI, without replacing the core system
Paddy, Forward Deployed Engineer - PaddyMaddy (sample engagement)

---

## The problem in numbers
- A simple auto claim took **11 days**; FNOL registration **2.5 days**
- **40,000** calls a month only asked "where is my claim?"
- The core claims system (1998) **could not be changed**

---

## What we did not do
- No big-bang replacement of the core system
- No AI that pays money on its own
- No new database for vectors (pgvector in the existing PostgreSQL)

---

## Architecture on one slide
Customer / agent -> Claims app (Next.js) -> Claims API (FastAPI)
-> Intake graph (LangGraph: extract, photos, voice, policy RAG, route)
-> MCP tools: claim status (facade over legacy), SAP payment, ServiceNow SIU
Platform: AKS in East US, Entra ID SSO, Key Vault, CI/CD with OIDC

---

## Strangler fig for claim status
Facade in front of the legacy system -> shadow traffic -> parity report
First shadow run: **72% parity** (a status code mapped wrongly) -> fixed -> **100%** -> canary 10% -> new

---

## The intake decision is explainable
Every route comes with the clause: MOT-2.1 covered, MOT-2.3 deductible, AUTO-4.1 excluded (from the voice note)

---

## Evidence before go-live
- 20-claim golden set: route, citation, extraction accuracy **1.0**, fast-track false positives **0**
- UAT 20 cases mapped to 9 requirements; go/no-go gate reads the evidence
- Red-team and RBAC tests in CI

---

## Results after 6 weeks (pilot, sample figures)
| Measure | Before | After |
|---|---|---|
| FNOL registration | 2.5 days | 52 minutes |
| Simple claims settled within 3 days | 8% | 31% |
| Status calls per month | 40,000 | 26,500 |

---

## What I would do differently
- Label the golden set with two people from day one (one label error cost a day)
- Put the business metric (hand-offs, overrides) into the canary gate from the start

---

## Questions
Repository and case study: github.com/paddymaddy/fde-portfolio (sample)
