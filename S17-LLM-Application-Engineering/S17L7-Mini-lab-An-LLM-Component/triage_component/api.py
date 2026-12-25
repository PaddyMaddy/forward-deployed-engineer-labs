"""HTTP API for the component: POST /triage {"text": "..."}.

  uvicorn triage_component.api:app --port 8000      (uses the providers whose keys are set: OpenAI, then Anthropic, then Gemini)
"""
from __future__ import annotations

import os

from fastapi import FastAPI
from pydantic import BaseModel, Field

from .component import TriageComponent
from .tools import Toolbox, servicenow

app = FastAPI(title="PaddyMaddy triage component", version="1.0.0")


class TicketIn(BaseModel):
    text: str = Field(min_length=3, max_length=4000)


def default_providers():
    chain = []
    if os.getenv("OPENAI_API_KEY"):
        import openai
        from .adapters import OpenAIAdapter
        chain.append(("openai", OpenAIAdapter(openai.OpenAI(max_retries=0))))
    if os.getenv("ANTHROPIC_API_KEY"):
        import anthropic
        from .adapters import AnthropicAdapter
        chain.append(("anthropic", AnthropicAdapter(anthropic.Anthropic(max_retries=0))))
    if os.getenv("GEMINI_API_KEY"):
        from google import genai
        from .adapters import GeminiAdapter
        chain.append(("gemini", GeminiAdapter(genai.Client())))
    return chain


COMPONENT = None


@app.post("/triage")
def triage(t: TicketIn) -> dict:
    global COMPONENT
    if COMPONENT is None:
        COMPONENT = TriageComponent(default_providers(), Toolbox(servicenow()))
    return COMPONENT.handle(t.text).to_dict()


@app.get("/healthz")
def healthz() -> dict:
    return {"status": "ok"}
