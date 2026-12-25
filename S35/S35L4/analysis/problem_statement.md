# Problem analysis: the request vs the problem

## The request (feature)
"A chatbot so claimants can check their claim status." (Alex Rivera, sample, Dec 7, 2026)

## Five whys
1. Why do claimants call about status? Because they cannot see their claim.
2. Why can't they (or the call center) see it? Because it is not in CoreClaims yet; it is in a mailbox or a backlog.
3. Why is it not in CoreClaims? Because intake takes 2.6 business days (median), 5.0 at p90, and 22% of claims wait for documents.
4. Why does intake take that long? Because every claim is opened, checked and retyped by hand (14 min of touch time) from
   a shared mailbox with no ownership, and missing documents are found late.
5. Why is it manual? Because documents arrive as unstructured PDFs and the checks live in people's heads (tacit rules).

**Root cause:** manual, late intake of unstructured documents with unwritten rules, not the lack of a status channel.

## MECE problem tree
```mermaid
flowchart TD
  P["Claims take 2.6 days (median) to be registered; status calls follow"]
  P --> A["Work arrives faster than it is processed"]
  P --> B["Work is done more than once"]
  P --> C["Work waits for inputs"]
  A --> A1["14 min touch time per claim: retyping 38 fields"]
  A --> A2["Month-end peaks: 3x daily volume"]
  A --> A3["No ownership in the shared mailbox: double handling"]
  B --> B1["6.5% claims with critical keying errors: 25 min rework each"]
  B --> B2["Unwritten rules: gross vs net amount (TK-5)"]
  B --> B3["Duplicates from two channels (TK-6)"]
  C --> C1["22% incomplete at first submission"]
  C --> C2["Missing documents noticed on day 2-3, not day 0"]
  C --> C3["High-value claims wait in a paper tray"]
```
The branches do not overlap (more arriving / repeated / waiting) and together explain the delay.

## Problem statement
Cascade Mutual Health (sample) registers paper and PDF claims a median of 2.6 business days (p90 5.0) after the
documents arrive, because each claim is checked and retyped by hand (14.0 minutes), 6.5% need rework and 22% wait for
missing documents that are found late. This drives status calls and costs about $168,750 a month in intake and
rework effort. Success is registration within one business day for 90% of claims, at a third of the effort.

## What we tell Alex
A status chatbot would answer "not yet registered" faster. Fixing intake removes most of the calls. We propose to fix
intake first and add status messages (an email when the claim is registered) as a small part of the same work.
