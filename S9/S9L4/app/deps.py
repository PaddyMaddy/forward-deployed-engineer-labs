"""Dependencies: small functions FastAPI calls for you and injects into endpoints (and replaces in tests)."""
from __future__ import annotations

from collections.abc import Iterator
from functools import lru_cache
from typing import Annotated

from fastapi import Depends, Header, HTTPException, Query, Request
from langchain_core.runnables import Runnable

from app import llm
from app.config import Settings, get_settings
from app.store import TicketStore

_store = TicketStore()


def get_store() -> Iterator[TicketStore]:
    """A yield dependency: code after `yield` runs when the response is done (close a DB session there)."""
    yield _store


@lru_cache
def _chain_for(settings: Settings) -> Runnable:
    return llm.build_chain(settings)


def get_chain(settings: Annotated[Settings, Depends(get_settings)]) -> Runnable:
    return _chain_for(settings)


class Pagination:
    """A class as a dependency: query parameters with validation, reusable on every list endpoint."""

    def __init__(self, limit: Annotated[int, Query(ge=1, le=100)] = 20, offset: Annotated[int, Query(ge=0)] = 0):
        self.limit, self.offset = limit, offset


def current_agent(x_agent: Annotated[str | None, Header()] = None) -> str:
    """Placeholder identity from a header (real authentication comes later)."""
    if not x_agent:
        raise HTTPException(401, "X-Agent header required")
    return x_agent


def request_id(request: Request) -> str:
    return request.scope.get("state", {}).get("request_id", "-")


Store = Annotated[TicketStore, Depends(get_store)]
Chain = Annotated[Runnable, Depends(get_chain)]
Page = Annotated[Pagination, Depends()]
Agent = Annotated[str, Depends(current_agent)]
RequestId = Annotated[str, Depends(request_id)]
