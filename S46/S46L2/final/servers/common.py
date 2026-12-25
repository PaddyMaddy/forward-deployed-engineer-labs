"""Shared guard rails for the MCP servers: least-privilege policy, rate limits and a call log."""
from __future__ import annotations

import json
import logging
import os
import threading
import time
from datetime import datetime, timezone
from pathlib import Path

import yaml
from mcp.server.mcpserver.exceptions import ToolError

ROOT = Path(__file__).resolve().parents[1]
logging.getLogger("httpx").setLevel(logging.WARNING)          # no per-request log lines on the console
logging.getLogger("mcp").setLevel(logging.ERROR)              # tool errors are returned to the caller; no duplicate console lines
POLICY = yaml.safe_load((ROOT / "config" / "service-accounts.yaml").read_text())
LIMITS = yaml.safe_load((ROOT / "config" / "limits.yaml").read_text())
CALL_LOG = Path(os.getenv("MCP_CALL_LOG", ROOT / "out" / "mcp-calls.jsonl"))


class RateLimiter:
    """Token bucket: `rate` calls per second on average, bursts up to `burst`."""

    def __init__(self, rate: float, burst: int, clock=time.monotonic):
        self.rate, self.burst, self.clock = rate, burst, clock
        self.tokens, self.last, self.lock = float(burst), clock(), threading.Lock()

    def take(self) -> None:
        with self.lock:
            now = self.clock()
            self.tokens = min(self.burst, self.tokens + (now - self.last) * self.rate)
            self.last = now
            if self.tokens < 1:
                raise ToolError(f"rate limit reached: retry in {(1 - self.tokens) / self.rate:.1f} s")
            self.tokens -= 1


def limiter(system: str) -> RateLimiter:
    return RateLimiter(LIMITS[system]["rate"], LIMITS[system]["burst"])


def writes_enabled() -> bool:
    return os.getenv(POLICY["servicenow"]["writes_enabled_env"], "false").lower() == "true"


def log_call(system: str, tool: str, args: dict, outcome: str) -> None:
    CALL_LOG.parent.mkdir(parents=True, exist_ok=True)
    with CALL_LOG.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps({"time_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "system": system,
                             "account": POLICY[system]["account"], "tool": tool, "args": args, "outcome": outcome}) + "\n")


def payload(result):
    """The data inside an MCP CallToolResult: structured content for lists, the JSON text for objects."""
    if result.is_error:
        raise RuntimeError(result.content[0].text if result.content else "tool error")
    if result.structured_content and "result" in result.structured_content:
        return result.structured_content["result"]
    return json.loads(result.content[0].text)
