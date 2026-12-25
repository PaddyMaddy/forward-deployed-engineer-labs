"""Ticket CRUD API: correct methods and status codes, a versioned URL space, OpenAPI docs, Basic auth for admin.

    fastapi dev app/main.py        (or: uvicorn app.main:app --reload)   ->  http://127.0.0.1:8000/docs
"""
from __future__ import annotations

import os
import secrets
from typing import Annotated

from fastapi import APIRouter, Depends, FastAPI, HTTPException, Query, Response, status
from fastapi.responses import JSONResponse
from fastapi.security import HTTPBasic, HTTPBasicCredentials

from app.models import Problem, Status, Ticket, TicketCreate, TicketPage, TicketReplace, TicketUpdate, TicketV2
from app.store import TicketStore

app = FastAPI(
    title="PaddyMaddy Ticket API",
    version="2.0.0",
    description="Service-desk tickets. v1 is stable; v2 renames `title` to `summary` and adds links.",
    openapi_tags=[{"name": "tickets v1", "description": "Stable"}, {"name": "tickets v2", "description": "Newest"},
                  {"name": "admin", "description": "HTTP Basic auth"}],
)
store = TicketStore()
NOT_FOUND = {404: {"model": Problem, "description": "No such ticket"}}


@app.exception_handler(HTTPException)
def problem(request, exc: HTTPException) -> JSONResponse:
    body = Problem(title=exc.detail if isinstance(exc.detail, str) else "Error", status=exc.status_code)
    return JSONResponse(body.model_dump(), status_code=exc.status_code, headers=exc.headers,
                        media_type="application/problem+json")


def get_store() -> TicketStore:
    return store


Store = Annotated[TicketStore, Depends(get_store)]


def found(t: Ticket | None) -> Ticket:
    if t is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Ticket not found")
    return t


v1 = APIRouter(prefix="/v1/tickets", tags=["tickets v1"])


@v1.post("", status_code=status.HTTP_201_CREATED, response_model=Ticket)
def create_ticket(data: TicketCreate, response: Response, s: Store) -> Ticket:
    t = s.create(data)
    response.headers["Location"] = f"/v1/tickets/{t.id}"
    return t


@v1.get("", response_model=TicketPage)
def list_tickets(s: Store, status_: Annotated[Status | None, Query(alias="status")] = None,
                 limit: Annotated[int, Query(ge=1, le=100)] = 20, offset: Annotated[int, Query(ge=0)] = 0) -> TicketPage:
    items, total = s.list(status_, limit, offset)
    return TicketPage(items=items, total=total, limit=limit, offset=offset)


@v1.get("/{ticket_id}", response_model=Ticket, responses=NOT_FOUND)
def get_ticket(ticket_id: int, s: Store) -> Ticket:
    return found(s.get(ticket_id))


@v1.put("/{ticket_id}", response_model=Ticket, responses=NOT_FOUND)
def replace_ticket(ticket_id: int, data: TicketReplace, s: Store) -> Ticket:
    found(s.get(ticket_id))
    return found(s.update(ticket_id, data.model_dump()))


@v1.patch("/{ticket_id}", response_model=Ticket, responses=NOT_FOUND)
def update_ticket(ticket_id: int, data: TicketUpdate, s: Store) -> Ticket:
    return found(s.update(ticket_id, data.model_dump(exclude_unset=True)))     # only the fields the client sent


@v1.delete("/{ticket_id}", status_code=status.HTTP_204_NO_CONTENT, responses=NOT_FOUND)
def delete_ticket(ticket_id: int, s: Store) -> Response:
    if not s.delete(ticket_id):
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Ticket not found")
    return Response(status_code=status.HTTP_204_NO_CONTENT)


v2 = APIRouter(prefix="/v2/tickets", tags=["tickets v2"])


@v2.get("/{ticket_id}", response_model=TicketV2, responses=NOT_FOUND)
def get_ticket_v2(ticket_id: int, s: Store) -> TicketV2:
    t = found(s.get(ticket_id))
    return TicketV2(id=t.id, summary=t.title, requester=t.requester, priority=t.priority, status=t.status,
                    links={"self": f"/v2/tickets/{t.id}", "v1": f"/v1/tickets/{t.id}"})


basic = HTTPBasic()


def admin(credentials: Annotated[HTTPBasicCredentials, Depends(basic)]) -> str:
    """HTTP Basic: fine for an internal admin call over HTTPS; compare in constant time."""
    user_ok = secrets.compare_digest(credentials.username.encode(), os.getenv("ADMIN_USER", "paddy").encode())
    pass_ok = secrets.compare_digest(credentials.password.encode(), os.getenv("ADMIN_PASSWORD", "change me now").encode())
    if not (user_ok and pass_ok):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid credentials", headers={"WWW-Authenticate": "Basic"})
    return credentials.username


adm = APIRouter(prefix="/v1/admin", tags=["admin"])


@adm.get("/stats")
def stats(user: Annotated[str, Depends(admin)], s: Store) -> dict:
    _, total = s.list(None, 1, 0)
    return {"tickets": total, "asked_by": user}


app.include_router(v1)
app.include_router(v2)
app.include_router(adm)
