"""Sampling settings on a real local model: temperature reshapes the next-token distribution; top_p trims its tail;
temperature 0 (greedy) repeats itself, higher temperatures vary."""
from local_model import generate, next_token_table

PROMPT = "Write a one-line subject for an email telling staff the VPN will be down tonight."


def main() -> None:
    print("Next-token probabilities after 'The VPN outage was caused by a' (top 5):")
    for t, row in next_token_table("The VPN outage was caused by a").items():
        print(f"  T={t:<4} " + "  ".join(f"{tok!r}:{p:.2f}" for tok, p in row))
    print()
    runs = [("T=0 (greedy), run 1", dict(temperature=0.0)), ("T=0 (greedy), run 2", dict(temperature=0.0)),
            ("T=0.7, seed 1", dict(temperature=0.7, seed=1)), ("T=0.7, seed 2", dict(temperature=0.7, seed=2)),
            ("T=1.3, seed 1", dict(temperature=1.3, seed=1)), ("T=1.3, top_p=0.5, seed 1", dict(temperature=1.3, top_p=0.5, seed=1))]
    for label, kw in runs:
        text, _, _ = generate(PROMPT, "You write short, clear internal IT notices.", max_new_tokens=24, **kw)
        print(f"{label:<26} {text.splitlines()[0][:90]}")


if __name__ == "__main__":
    main()
