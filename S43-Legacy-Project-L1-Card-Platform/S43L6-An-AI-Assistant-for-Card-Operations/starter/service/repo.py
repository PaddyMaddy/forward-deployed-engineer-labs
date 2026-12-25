"""Where the interest service reads its data. L3: the legacy files (read-only). L4 adds a SQL repository."""
from __future__ import annotations

import os
from pathlib import Path

from .records import read_file

ROOT = Path(__file__).resolve().parents[1]


class FileRepo:
    """Reads the same files as the batch (the legacy system stays the system of record)."""

    def __init__(self, data: Path | str = ROOT / "legacy" / "data"):
        self.data = Path(data)

    def accounts(self) -> list[dict]:
        return read_file(self.data / "ACCTDATA.dat", "ACCOUNT")

    def account(self, acct_id: int) -> dict | None:
        return next((a for a in self.accounts() if a["acct_id"] == acct_id), None)

    def balances(self, acct_id: int | None = None) -> list[dict]:
        rows = read_file(self.data / "TCATBAL.dat", "TCATBAL")
        return [r for r in rows if acct_id is None or r["acct_id"] == acct_id]

    def disclosure(self) -> list[dict]:
        return read_file(self.data / "DISCGRP.dat", "DISCGRP")


def make_repo():
    kind = os.getenv("CARDOPS_REPO", "file")
    if kind == "sql":
        from .sqlrepo import SqlRepo   # added in the data-migration step
        return SqlRepo(os.getenv("CARDOPS_DB", str(ROOT / "out" / "cardops.db")))
    return FileRepo(os.getenv("CARDOPS_DATA", ROOT / "legacy" / "data"))
