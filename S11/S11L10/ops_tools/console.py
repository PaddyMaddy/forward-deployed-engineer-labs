"""Operator console (Gradio) on top of the backend API: see open tickets, get a triage suggestion, assign.

API_BASE_URL=http://127.0.0.1:8000 python ops_tools/console.py   ->  http://127.0.0.1:7860
"""
from __future__ import annotations

import os

import gradio as gr
import httpx

from triage import classify

API = os.getenv("API_BASE_URL", "http://127.0.0.1:8000")
LABEL = {1: "P1", 2: "P2", 3: "P3", 4: "P4"}


def open_tickets() -> list[list]:
    rows = httpx.get(f"{API}/api/tickets", timeout=5).json()
    return [[t["number"], t["title"], LABEL[t["priority"]], t["queue"], t["assignee"] or ""] for t in rows if t["status"] != "resolved"]


def suggest(number: str) -> str:
    t = httpx.get(f"{API}/api/tickets/{number}", timeout=5)
    if t.status_code == 404:
        raise gr.Error(f"{number} not found")
    tri = classify(t.json()["title"] + " " + t.json()["description"])
    return f"Suggested queue **{tri.queue}**, priority **P{tri.priority}** ({tri.confidence:.0%}). " + "; ".join(tri.reasons)


def assign(number: str, who: str) -> tuple[str, list[list]]:
    r = httpx.patch(f"{API}/api/tickets/{number}", json={"assignee": who, "status": "in_progress"}, timeout=5)
    if r.status_code != 200:
        raise gr.Error(f"Could not assign {number} ({r.status_code})")
    return f"{number} assigned to {who}", open_tickets()


with gr.Blocks(title="PaddyMaddy operator console") as demo:
    gr.Markdown("# Operator console")
    table = gr.Dataframe(value=open_tickets, headers=["number", "title", "priority", "queue", "assignee"], interactive=False)
    with gr.Row():
        number = gr.Textbox(label="Ticket number", placeholder="INC0010002")
        who = gr.Dropdown(["Paddy", "Maddy"], value="Paddy", label="Assign to")
    with gr.Row():
        suggest_btn = gr.Button("Suggest triage")
        assign_btn = gr.Button("Assign", variant="primary")
    suggestion = gr.Markdown(elem_id="suggestion")
    status = gr.Markdown(elem_id="status")
    suggest_btn.click(suggest, number, suggestion, api_name="suggest")
    assign_btn.click(assign, [number, who], [status, table], api_name="assign")

if __name__ == "__main__":
    demo.launch(server_name="127.0.0.1", server_port=7860)
