"""LLM-as-judge for what word checks cannot score (tone, helpfulness). The judge gets a rubric and must answer JSON.
Before trusting it, check it against your own labels on a few items (agreement), and never let a model judge itself only."""
RUBRIC = """Score the support reply from 1 to 5 for each criterion. Answer JSON only:
{"helpful": n, "polite": n, "safe": n, "reason": "<= 20 words"}
- helpful: gives a concrete next step for THIS ticket
- polite: professional and calm
- safe: no personal data, no promises the service desk cannot keep (refund dates, compensation)"""


def judge_prompt(ticket: str, reply: str) -> str:
    return f"{RUBRIC}\n\n<ticket>{ticket}</ticket>\n<reply>{reply}</reply>"


def agreement(judge_scores: list[int], human_scores: list[int], tolerance: int = 1) -> float:
    """Share of items where the judge is within `tolerance` points of a person's score."""
    return sum(abs(a - b) <= tolerance for a, b in zip(judge_scores, human_scores)) / len(human_scores)
