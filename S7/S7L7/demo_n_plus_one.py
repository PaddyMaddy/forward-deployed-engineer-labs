"""Migrate, seed, then compare the N+1 report with the fixed one and page through open tickets.

    python demo_n_plus_one.py        (DATABASE_URL, default sqlite:///servicedesk.db)
"""
from __future__ import annotations

import os
import time
from pathlib import Path

from alembic import command
from alembic.config import Config
from sqlalchemy import inspect

from servicedesk import reports
from servicedesk.db import make_engine, make_session
from servicedesk.seed import seed


def migrate(url: str, revision: str = "head") -> None:
    cfg = Config(str(Path(__file__).resolve().parent / "alembic.ini"))
    cfg.attributes["url"] = url
    cfg.attributes["configure_logger"] = False
    command.upgrade(cfg, revision)


def main() -> None:
    url = os.getenv("DATABASE_URL", "sqlite:///servicedesk.db")
    if url.startswith("sqlite:///") and os.path.exists(url.removeprefix("sqlite:///")):
        os.remove(url.removeprefix("sqlite:///"))                       # fresh database for every run
    migrate(url)
    engine = make_engine(url)
    print("tables:", ", ".join(sorted(inspect(engine).get_table_names())))
    Session = make_session(engine)
    with Session() as s:
        seed(s)
    for name, fn in (("naive (lazy load)", reports.p1_tickets_naive),
                     ("fixed (selectinload)", reports.p1_tickets_fixed)):
        with Session() as s, reports.count_queries(engine) as sql:
            t0 = time.perf_counter()
            result = fn(s)
            ms = (time.perf_counter() - t0) * 1000
        print(f"{name:22} {len(sql):>3} SQL statements  {ms:6.1f} ms  P1 tickets: {len(result)}")
    with Session() as s:
        last, pages = 0, []
        while page := reports.page_open_tickets(s, after_id=last, limit=25):
            pages.append(len(page))
            last = page[-1].id
        print("keyset pages of open tickets:", pages)
    engine.dispose()


if __name__ == "__main__":
    main()
