"""Hugging Face Space (Gradio SDK). The Space runs `app.py`; settings are in the README front matter."""
import gradio as gr

from triage_core import classify

LABEL = {1: "P1 Critical", 2: "P2 High", 3: "P3 Moderate", 4: "P4 Low"}


def triage(text: str) -> tuple[str, str, str]:
    t = classify(text)
    return t.queue, LABEL[t.priority], "\n".join(f"- {r}" for r in t.reasons)


demo = gr.Interface(fn=triage, inputs=gr.Textbox(label="Ticket text", lines=5),
                    outputs=[gr.Textbox(label="Queue"), gr.Textbox(label="Priority"), gr.Markdown(label="Why")],
                    title="PaddyMaddy triage desk", examples=["My laptop battery is swelling", "VPN drops on home wifi"],
                    flagging_mode="never")

if __name__ == "__main__":
    demo.launch()
