"""Exception routing: every problem goes to the team that can fix it, with an SLA; transient SAP errors are retried
with exponential backoff and, when retries run out, parked in a dead-letter queue for replay."""
from __future__ import annotations

import time
from dataclasses import dataclass

import httpx

from .sap_client import SapError


@dataclass(frozen=True)
class Route:
    queue: str
    owner: str
    sla_hours: int


ROUTES = {
    "ap-data": Route("ap-data", "AP clerk", 8),
    "vendor-master": Route("vendor-master", "Vendor master team", 24),
    "buyer": Route("buyer", "Purchasing buyer", 24),
    "receiving": Route("receiving", "Warehouse receiving", 24),
    "non-po": Route("non-po", "Cost-center approver", 48),
    "duplicates": Route("duplicates", "AP lead", 4),
    "dead-letter": Route("dead-letter", "Integration on-call", 2),
}
CODE_TO_QUEUE = {
    "TOTAL_MISMATCH": "ap-data", "SUBTOTAL_MISMATCH": "ap-data", "LINE_MATH": "ap-data", "TAX_RATE": "ap-data",
    "LOW_CONFIDENCE": "ap-data", "MISSING_FIELD": "ap-data", "BAD_VALUE": "ap-data", "NO_LINES": "ap-data", "FUTURE_DATE": "ap-data",
    "BAD_EIN": "vendor-master", "WRONG_BUYER": "vendor-master", "SUPPLIER_UNKNOWN": "vendor-master", "SUPPLIER_BLOCKED": "vendor-master",
    "M8/415": "vendor-master", "M8/152": "vendor-master",
    "PO_NOT_FOUND": "buyer", "PO_SUPPLIER_MISMATCH": "buyer", "LINE_NOT_ON_PO": "buyer", "PRICE_VARIANCE": "buyer",
    "QTY_OVER_GR": "receiving", "NO_PO": "non-po", "M8/108": "duplicates",
}
PRIORITY = ["duplicates", "vendor-master", "buyer", "receiving", "ap-data", "non-po", "dead-letter"]


def route_for(codes: list[str]) -> Route:
    """The most important queue wins (a duplicate is handled before a typo)."""
    queues = {CODE_TO_QUEUE.get(c, "ap-data") for c in codes} or {"ap-data"}
    return ROUTES[min(queues, key=PRIORITY.index)]


class DeadLetter(Exception):
    pass


def transient(e: Exception) -> bool:
    return isinstance(e, httpx.TransportError) or (isinstance(e, SapError) and e.status in (429, 502, 503, 504))


def with_retries(fn, attempts: int = 3, base_delay: float = 0.5, sleep=time.sleep, on_retry=None):
    for n in range(1, attempts + 1):
        try:
            return fn()
        except Exception as e:  # noqa: BLE001
            if not transient(e):
                raise
            if n == attempts:
                raise DeadLetter(f"gave up after {attempts} attempts: {e}") from e
            if on_retry:
                on_retry(n, e)
            sleep(base_delay * 2 ** (n - 1))
