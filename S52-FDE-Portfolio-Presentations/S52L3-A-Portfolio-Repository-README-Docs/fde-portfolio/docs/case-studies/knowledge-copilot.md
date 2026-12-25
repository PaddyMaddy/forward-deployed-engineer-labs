# Case study: Knowledge copilot

## Context
A policy assistant for all staff, with HR and finance documents restricted by group and tenant.

## My role
Forward deployed engineer: discovery, architecture, build, evaluation, go-live support.

## What I built
Ingestion with ACL front matter, hybrid retrieval (vector + BM25, RRF), citations and abstention, Entra ID SSO, RAGAS launch gate, OpenTelemetry traces.

## Evidence
See [the eval reports](../eval-reports.md#knowledge-copilot).

## What I learned
Filter by permission before ranking, never after; log document IDs, never document text.
