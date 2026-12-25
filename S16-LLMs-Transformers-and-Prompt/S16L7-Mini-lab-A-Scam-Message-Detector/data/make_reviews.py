"""Generate data/reviews.csv: 120 sample app-store style reviews of "PM Desk", PaddyMaddy's help-desk app (fixed seed)."""
import csv
import random
from pathlib import Path

ASPECTS = {
    "search": (["Ticket search finds the right ticket in seconds", "The new search with filters is excellent"],
               ["Search is slow and misses older tickets", "Searching by customer name returns nothing"]),
    "mobile app": (["The mobile app is clean and quick", "Updating tickets from my phone is easy"],
                   ["The mobile app crashes when I attach a photo", "The Android app logs me out every day"]),
    "notifications": (["Notifications arrive instantly", "I like the daily digest email"],
                      ["Too many notifications, I cannot mute them per queue", "Push notifications arrive hours late"]),
    "dashboard": (["The SLA dashboard is very clear", "Managers love the queue dashboard"],
                  ["The dashboard takes a minute to load", "Dashboard charts do not export to Excel"]),
    "price": (["Fair price for a small team", "Good value compared with bigger tools"],
              ["The price went up 30 percent this year", "Per-agent pricing is too expensive for us"]),
    "support": (["Support replied within an hour and fixed it", "Very helpful onboarding call"],
                ["Support takes days to answer", "Support closed my request without a fix"]),
    "integrations": (["The ServiceNow integration saved us hours", "Slack integration works well"],
                     ["The Jira sync creates duplicate tickets", "No integration with our CRM yet"]),
}
WEIGHTS = {"search": 1.0, "mobile app": 1.3, "notifications": 1.0, "dashboard": 0.8, "price": 0.9, "support": 0.7, "integrations": 0.8}
NEG_BIAS = {"mobile app": 0.65, "notifications": 0.55, "price": 0.5, "search": 0.3, "dashboard": 0.35, "support": 0.3, "integrations": 0.4}


def generate(n: int = 120, seed: int = 9) -> list[dict]:
    rng = random.Random(seed)
    names = list(ASPECTS)
    rows = []
    for i in range(n):
        picked = rng.choices(names, weights=[WEIGHTS[a] for a in names], k=rng.choice([1, 2, 2, 3]))
        picked = list(dict.fromkeys(picked))
        parts, score = [], 0
        for a in picked:
            neg = rng.random() < NEG_BIAS[a]
            parts.append(rng.choice(ASPECTS[a][1 if neg else 0]))
            score += -1 if neg else 1
        stars = max(1, min(5, 3 + score + rng.choice([-1, 0, 0, 1])))
        rows.append({"review_id": f"REV-{i + 1:04d}", "stars": stars, "text": ". ".join(parts) + "."})
    return rows


if __name__ == "__main__":
    out = Path(__file__).parent / "reviews.csv"
    rows = generate()
    with out.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["review_id", "stars", "text"], lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(f"wrote {out.name}: {len(rows)} reviews")
