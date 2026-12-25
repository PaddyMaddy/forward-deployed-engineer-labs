"""Database access. DATABASE_URL wins; otherwise the URL is built from DB_* settings and a password FILE
(a Docker / Compose secret mounted at /run/secrets/...), never from a plain environment variable."""
from __future__ import annotations

import os
import uuid
from datetime import UTC, datetime
from pathlib import Path

from sqlalchemy import DateTime, String, Text, create_engine, text
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column


def database_url() -> str:
    if os.getenv("DATABASE_URL"):
        return os.environ["DATABASE_URL"]
    if os.getenv("DB_PASSWORD_FILE"):
        pw = Path(os.environ["DB_PASSWORD_FILE"]).read_text().strip()
        return f"postgresql+psycopg://{os.getenv('DB_USER', 'summary')}:{pw}@{os.getenv('DB_HOST', 'db')}:5432/{os.getenv('DB_NAME', 'summary')}"
    return "sqlite:///./local.db"


class Base(DeclarativeBase):
    pass


class Job(Base):
    __tablename__ = "jobs"
    id: Mapped[str] = mapped_column(String(32), primary_key=True, default=lambda: uuid.uuid4().hex)
    text: Mapped[str] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String(16), default="queued")
    summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(UTC))


engine = create_engine(database_url(), pool_pre_ping=True)


def init_db() -> None:
    """Create the tables once. The api and both workers start together: a PostgreSQL advisory lock makes them take turns,
    otherwise two CREATE TABLE statements race and one container crashes on start."""
    with engine.begin() as conn:
        if conn.dialect.name == "postgresql":
            conn.execute(text("SELECT pg_advisory_xact_lock(4210)"))
        Base.metadata.create_all(conn)


def session() -> Session:
    return Session(engine, expire_on_commit=False)
