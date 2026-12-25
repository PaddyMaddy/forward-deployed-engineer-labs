"""Command line entry point: `triage "VPN down for all users" --vip`."""
from __future__ import annotations

import argparse

from . import __version__
from .core import triage
from .log import setup


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="triage", description="Suggest a queue and priority for a ticket title")
    p.add_argument("title")
    p.add_argument("--vip", action="store_true", help="caller is a VIP: one priority higher")
    p.add_argument("--log-level", default="WARNING")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    args = p.parse_args(argv)
    setup(args.log_level)
    t = triage(args.title, vip=args.vip)
    print(f"queue={t.queue} priority={t.priority}")
    return 0
