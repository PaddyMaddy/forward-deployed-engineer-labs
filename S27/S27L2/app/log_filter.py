"""A logging filter that redacts every record before any handler writes it: application logs never hold PII or keys."""
from __future__ import annotations

import logging

from app.redaction import redact


class RedactingFilter(logging.Filter):
    def filter(self, record: logging.LogRecord) -> bool:
        record.msg = redact(record.getMessage())[0]
        record.args = ()
        return True


def setup(path: str | None = None) -> logging.Logger:
    log = logging.getLogger("pm.copilot")
    log.handlers.clear()
    handler = logging.FileHandler(path, encoding="utf-8") if path else logging.StreamHandler()
    handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(name)s %(message)s"))
    handler.addFilter(RedactingFilter())
    log.addHandler(handler)
    log.setLevel(logging.INFO)
    log.propagate = False
    return log
