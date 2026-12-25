"""SQLAlchemy 2 models. PostgreSQL in production (DATABASE_URL), SQLite for local runs and tests."""
from __future__ import annotations

from datetime import date, datetime, timezone

from sqlalchemy import JSON, Date, ForeignKey, Integer, String, Text, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, relationship
from sqlalchemy.pool import StaticPool


class Base(DeclarativeBase):
    pass


def now() -> datetime:
    return datetime.now(timezone.utc)


class Conversation(Base):
    __tablename__ = "conversations"
    id: Mapped[int] = mapped_column(primary_key=True)
    customer_email: Mapped[str] = mapped_column(String(200))
    status: Mapped[str] = mapped_column(String(20), default="bot")          # bot | handoff | agent | closed
    agent: Mapped[str | None] = mapped_column(String(200), default=None)
    misses: Mapped[int] = mapped_column(Integer, default=0)                  # consecutive "can't find it" answers
    created: Mapped[datetime] = mapped_column(default=now)
    messages: Mapped[list["Message"]] = relationship(back_populates="conversation", order_by="Message.id")


class Message(Base):
    __tablename__ = "messages"
    id: Mapped[int] = mapped_column(primary_key=True)
    conversation_id: Mapped[int] = mapped_column(ForeignKey("conversations.id"))
    role: Mapped[str] = mapped_column(String(20))                            # customer | bot | agent | system
    text: Mapped[str] = mapped_column(Text)
    meta: Mapped[dict] = mapped_column(JSON, default=dict)
    created: Mapped[datetime] = mapped_column(default=now)
    conversation: Mapped[Conversation] = relationship(back_populates="messages")


class Order(Base):
    __tablename__ = "orders"
    id: Mapped[str] = mapped_column(String(20), primary_key=True)
    customer_email: Mapped[str] = mapped_column(String(200))
    amount_usd: Mapped[int] = mapped_column(Integer)
    status: Mapped[str] = mapped_column(String(20))                          # processing | shipped | delivered | refunded
    delivered_on: Mapped[date | None] = mapped_column(Date, default=None)


def make_engine(url: str):
    if url.startswith("sqlite") and ":memory:" in url:
        return create_engine(url, connect_args={"check_same_thread": False}, poolclass=StaticPool)
    return create_engine(url, connect_args={"check_same_thread": False} if url.startswith("sqlite") else {})


def init_db(engine, today: date | None = None) -> None:
    Base.metadata.create_all(engine)
    today = today or date.today()
    with Session(engine) as s:
        if s.get(Order, "PM-ORD-1001") is None:
            s.add_all([Order(id="PM-ORD-1001", customer_email="paddy@paddymaddy.com", amount_usd=49, status="delivered", delivered_on=today.replace(day=1)),
                       Order(id="PM-ORD-1002", customer_email="paddy@paddymaddy.com", amount_usd=349, status="delivered", delivered_on=today.replace(day=1)),
                       Order(id="PM-ORD-1003", customer_email="maddy@paddymaddy.com", amount_usd=89, status="processing")])
            s.commit()
