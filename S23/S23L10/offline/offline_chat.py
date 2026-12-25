"""Chat with the quantized model fully offline, through the local Ollama server on the CPU.

Before you run it: `ollama create pm-helpdesk -f offline/Modelfile`, then disconnect from the network.
Usage: python offline/offline_chat.py "My VPN keeps dropping at home"
"""
import sys

from ollama import Client

client = Client(host="http://127.0.0.1:11434")       # local only; nothing leaves the machine


def ask(question: str) -> dict:
    r = client.chat(model="pm-helpdesk", messages=[{"role": "user", "content": question}],
                    think=False, options={"temperature": 0.2, "num_ctx": 4096})
    tokens_per_s = r.eval_count / (r.eval_duration / 1e9) if r.eval_duration else 0.0
    return {"answer": r.message.content, "output_tokens": r.eval_count, "tokens_per_s": round(tokens_per_s, 1)}


if __name__ == "__main__":
    q = " ".join(sys.argv[1:]) or "My VPN keeps dropping at home"
    res = ask(q)
    print(res["answer"])
    print(f"\n[{res['output_tokens']} tokens, {res['tokens_per_s']} tokens/s on CPU]")
