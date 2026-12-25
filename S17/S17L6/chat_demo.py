"""A support chat that must remember the caller's name and ticket. Run it with each memory strategy, trace every call,
and find from the traces why one strategy forgets. The chat model is scripted (offline): it can only answer from what
it is sent, which is exactly the point."""
from __future__ import annotations

import re
from pathlib import Path

from memory import Memory, tokens
from tracing import Tracer, load

TURNS = ["Hi, I'm Maddy from the Austin office. My ticket is INC0010002.",
         "The VPN drops every few minutes since this morning.",
         "I already restarted the laptop twice.",
         "It also happens on the office Wi-Fi, not only at home.",
         "Can you remind me which ticket we are talking about, and my name?"]


def scripted_model(messages: list[dict]) -> str:
    """Answers the last question only from the text it received."""
    text = " ".join(m["content"] for m in messages)
    if "remind me" in messages[-1]["content"]:
        ticket = re.search(r"INC\d{7}", text)
        name = re.search(r"I'm (\w+)", text)
        return (f"We are talking about {ticket.group()} " if ticket else "I don't have the ticket number ") + \
               (f"and you are {name.group(1)}." if name else "and I don't know your name.")
    return "Noted."


def chat(strategy: str, tracer: Tracer) -> str:
    mem = Memory("You are the PaddyMaddy service-desk assistant.", strategy=strategy, window=4, budget=60)
    answer = ""
    for i, user in enumerate(TURNS, 1):
        mem.add("user", user)
        msgs = mem.messages()
        with tracer.span(f"{strategy}/turn{i}", {"messages": msgs}) as rec:
            answer = scripted_model(msgs)
            rec["response"], rec["tokens_in"] = answer, tokens(msgs)
        mem.add("assistant", answer)
    return answer


def main(path: Path = Path("traces") / "chat.jsonl") -> dict:
    path.unlink(missing_ok=True)
    tracer = Tracer(path)
    results = {}
    for s in ("full", "window", "budget", "summary"):
        results[s] = chat(s, tracer)
        last = [r for r in load(path) if r["step"] == f"{s}/turn5"][0]
        print(f"{s:<8} last call: {len(last['request']['messages'])} messages, {last['tokens_in']:>3} tokens -> {results[s]}")
    print(f"\ntraces written to {path} ({len(load(path))} lines). Why does 'window' forget? Its last request:")
    for m in [r for r in load(path) if r["step"] == "window/turn5"][0]["request"]["messages"]:
        print(f"  {m['role']:<9} {m['content'][:70]}")
    return results


if __name__ == "__main__":
    main()
