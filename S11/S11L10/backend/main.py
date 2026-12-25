"""One backend for the whole mini-lab: tickets API + streaming KB chat. Run: uvicorn backend.main:app --port 8000"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.chat import app as chat_app
from backend.tickets import app as tickets_app

app = FastAPI(title="PaddyMaddy assistant backend (sample)", version="1.0.0")
app.include_router(tickets_app.router)          # /api/health, /api/tickets ...
app.include_router(chat_app.router)             # /api/chat (SSE)
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:3000"], allow_methods=["GET", "POST", "PATCH"],
                   allow_headers=["Content-Type"])   # only needed if a browser calls the API directly
