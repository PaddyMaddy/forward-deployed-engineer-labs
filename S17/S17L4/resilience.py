"""Retries with exponential backoff and jitter, then fallback to the next provider.

Retry only what can succeed later: 408, 409, 429, 500, 502, 503, 504, 529 and connection / timeout errors.
Never retry 400 (bad request), 401 / 403 (key or permission) or 404: they will fail the same way again.
Turn the SDK's own retries off (max_retries=0) when you use this, or the two retry layers multiply.
"""
from __future__ import annotations

import logging
import random
import time
from typing import Callable

log = logging.getLogger("resilience")
RETRYABLE = {408, 409, 429, 500, 502, 503, 504, 529}


def status_of(exc: Exception) -> int | None:
    for attr in ("status_code", "code", "status"):
        v = getattr(exc, attr, None)
        if isinstance(v, int):
            return v
    return None


def is_retryable(exc: Exception) -> bool:
    if type(exc).__name__ in ("APIConnectionError", "APITimeoutError", "ConnectError", "ReadTimeout", "TimeoutException"):
        return True
    return status_of(exc) in RETRYABLE


def retry(fn: Callable, attempts: int = 3, base: float = 0.5, cap: float = 8.0, sleep=time.sleep, rng=random.random):
    for attempt in range(1, attempts + 1):
        try:
            return fn()
        except Exception as exc:                     # noqa: BLE001 - classified below
            if attempt == attempts or not is_retryable(exc):
                raise
            delay = min(cap, base * 2 ** (attempt - 1)) * (0.5 + rng() / 2)     # "equal jitter"
            log.warning("attempt %d failed (%s %s), retrying in %.2fs", attempt, type(exc).__name__, status_of(exc), delay)
            sleep(delay)


def with_fallback(chain: list[tuple[str, Callable]], **retry_kw) -> tuple[str, object, list[str]]:
    """Try each (name, fn) in order, each with retries. Returns (name used, result, log of failures)."""
    failures = []
    for name, fn in chain:
        try:
            return name, retry(fn, **retry_kw), failures
        except Exception as exc:                     # noqa: BLE001
            failures.append(f"{name}: {type(exc).__name__} {status_of(exc) or ''}".strip())
            log.error("provider %s failed, falling back", name)
    raise RuntimeError("all providers failed: " + "; ".join(failures))
