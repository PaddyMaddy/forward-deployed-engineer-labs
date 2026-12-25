"""Engine and session factory. DATABASE_URL picks the database; SQLite is the zero-setup default."""
from __future__ import annotations

import os

from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import sessionmaker

DEFAULT_URL = "sqlite:///servicedesk.db"


def normalise(url: str) -> str:
    """postgresql://... -> postgresql+psycopg://... (psycopg 3 driver)."""
    return url.replace("postgresql://", "postgresql+psycopg://", 1) if url.startswith("postgresql://") else url


def make_engine(url: str | None = None, echo: bool = False) -> Engine:
    url = normalise(url or os.getenv("DATABASE_URL", DEFAULT_URL))
    if url.startswith("sqlite"):
        return create_engine(url, echo=echo)
    return create_engine(
        url,
        echo=echo,
        pool_size=5,          # connections kept open
        max_overflow=10,      # extra connections under load, closed when returned
        pool_timeout=10,      # seconds to wait for a free connection before raising
        pool_pre_ping=True,   # test a connection before use (survives database restarts and idle timeouts)
        pool_recycle=1800,    # replace connections older than 30 minutes (load balancers drop idle ones)
    )


def make_session(engine: Engine) -> sessionmaker:
    return sessionmaker(engine, expire_on_commit=False)
