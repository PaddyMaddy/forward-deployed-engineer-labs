import re


def summarize(text: str, n: int = 2) -> str:
    para = max((p for p in text.split("\n\n") if p.strip()), key=len)
    return " ".join(re.split(r"(?<=[.!?])\s+", para.strip())[:n])
