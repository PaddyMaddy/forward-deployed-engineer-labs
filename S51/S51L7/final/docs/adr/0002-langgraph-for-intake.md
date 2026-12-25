# ADR 0002: Use LangGraph for the intake workflow

- Status: Accepted
- Date: 2026-11-15
- Deciders: Paddy, IT architect

## Context
Intake has branches (documents, photos, voice), a policy check and human review points. We need replayable state.

## Decision
Model intake as a LangGraph graph with typed state and checkpoints; models are injected so they can be swapped.

## Consequences
The team learns one framework; graph state doubles as the audit record of how a route was proposed.
