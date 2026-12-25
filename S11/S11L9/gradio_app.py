"""Gradio operator tool: paste a ticket, get queue, priority, reasons and a draft reply; see the open queue.

python gradio_app.py      ->  http://127.0.0.1:7860   (API docs: "Use via API" link at the bottom)
"""
from __future__ import annotations

import gradio as gr

from triage import classify, draft_reply, load_tickets

LABEL = {1: "P1 Critical", 2: "P2 High", 3: "P3 Moderate", 4: "P4 Low"}
EXAMPLES = ["My laptop battery is swelling and the case is bending",
            "VPN keeps dropping every few minutes on home wifi",
            "MFA prompt loops on my phone and I cannot sign in",
            "When is the next town hall?"]


def triage_ticket(text: str) -> tuple[str, str, str, str]:
    if not text.strip():
        raise gr.Error("Paste the ticket text first.")
    t = classify(text)
    reasons = "\n".join(f"- {r}" for r in t.reasons) + f"\n\nConfidence: {t.confidence:.0%}"
    return t.queue, LABEL[t.priority], reasons, draft_reply(text)


def open_queue():
    df = load_tickets()
    return df[df.status != "resolved"].sort_values(["priority", "age_hours"], ascending=[True, False])[
        ["number", "title", "priority", "queue", "status", "assignee", "age_hours"]]


with gr.Blocks(title="PaddyMaddy triage desk") as demo:
    gr.Markdown("# PaddyMaddy triage desk\nPaste a ticket. The tool suggests a queue, a priority and a reply; you decide.")
    with gr.Tab("Triage a ticket"):
        with gr.Row():
            with gr.Column():
                text = gr.Textbox(label="Ticket text", lines=6, placeholder="Paste the user's message")
                btn = gr.Button("Suggest queue and reply", variant="primary")
                gr.Examples(EXAMPLES, inputs=text)
            with gr.Column():
                queue = gr.Textbox(label="Suggested queue")
                priority = gr.Textbox(label="Suggested priority")
                reasons = gr.Markdown()
                reply = gr.Textbox(label="Draft reply (edit before sending)", lines=7)
        btn.click(triage_ticket, inputs=text, outputs=[queue, priority, reasons, reply], api_name="triage")
    with gr.Tab("Open queue"):
        table = gr.Dataframe(value=open_queue, interactive=False, label="Open tickets, most urgent first")
        gr.Button("Refresh").click(open_queue, outputs=table, api_name="open_queue")

if __name__ == "__main__":
    demo.launch(server_name="127.0.0.1", server_port=7860, theme=gr.themes.Soft())   # Gradio 6: theme and css go to launch()
