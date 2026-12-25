# SPEC-014: SLA due time and breach flag

Status: Approved by Maddy (service desk lead) on 2026-11-24
Owner: Paddy

## Why
Service-desk leads need to see which tickets will breach their SLA before they do.

## Requirements
- REQ-1: P1 tickets are due 4 hours after opening, counted on the clock (24x7).
- REQ-2: P2 tickets are due 8 clock hours after opening.
- REQ-3: P3 tickets are due 3 business days after opening, at the same time of day. Business days are Monday to Friday.
- REQ-4: P4 tickets are due 5 business days after opening, at the same time of day.
- REQ-5: A P3 or P4 ticket opened on a Saturday or Sunday starts counting on the next Monday at 09:00 (same time zone).
- REQ-6: `is_breached(priority, opened_at, now, resolved_at=None)` is true when the ticket is still open after its due
  time, or was resolved after its due time.
- REQ-7: Datetimes without a time zone raise ValueError.
- REQ-8: An unknown priority raises ValueError.

## Out of scope
Public holidays and per-customer business hours (SPEC-016).
