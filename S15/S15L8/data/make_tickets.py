"""Generate data/tickets.csv: 1,000 PaddyMaddy sample support tickets in 5 queues (fixed seed).

Tickets are built from parts (thing + problem + context + opener), so wording varies the way real tickets do,
about 5 % mention words from another queue (a laptop in a software ticket) and about 4 % carry the wrong
queue label (as when a person routes a ticket badly), to keep it realistic.
"""
import csv
import random
from pathlib import Path

PARTS = {
    "network": (["VPN", "Wi-Fi", "internet", "network share", "DNS", "proxy", "video calls", "remote desktop", "office network", "firewall"],
                ["keeps dropping", "is very slow", "is not connecting", "times out", "shows error 502", "disconnects every few minutes", "has high latency", "is unreachable"]),
    "access": (["my account", "MFA", "SSO login", "password reset", "the finance drive", "admin rights", "ServiceNow login", "the sales dashboard", "my email account", "the HR portal"],
               ["is locked", "does not accept my code", "loops back to sign-in", "link expired", "access is denied", "needs to be granted", "was disabled", "asks for a new password every day"]),
    "hardware": (["laptop", "monitor", "keyboard", "printer", "docking station", "headset", "battery", "charger", "webcam", "desk phone"],
                 ["is broken", "overheats", "flickers", "stopped working", "is swelling", "makes a clicking noise", "is not detected", "cracked"]),
    "billing": (["invoice", "refund", "payment", "credit note", "subscription", "billing statement", "card on file", "tax amount", "renewal price", "overdue reminder"],
                ["was charged twice", "has not arrived", "is wrong", "failed but money was taken", "shows a fee we did not agree", "needs a correction", "is missing", "was sent although we paid"]),
    "software": (["Excel", "the CRM app", "Outlook", "Teams", "the ERP report", "the PDF editor", "the analytics tool", "the browser", "the database client", "the calendar app"],
                 ["crashes on start", "shows an error after the update", "freezes when saving", "licence expired", "cannot export to CSV", "is stuck on loading", "needs the latest version", "will not install"]),
}
CONTEXT = ["", " since this morning", " for the whole team", " in the Denver office", " in the Austin office", " after the update", " on my second day", " again today", " before the client call"]
OPENERS = ["", "Hi team, ", "Urgent: ", "Please help, ", "Hello, ", "FYI "]
CROSS = {"software": "on my laptop", "hardware": "after the software update", "network": "on the new laptop", "access": "from the VPN", "billing": "in the CRM app"}


def generate(n: int = 1000, seed: int = 11) -> list[dict]:
    rng = random.Random(seed)
    rows = []
    for i in range(n):
        queue = rng.choice(list(PARTS))
        thing, problem = rng.choice(PARTS[queue][0]), rng.choice(PARTS[queue][1])
        text = f"{rng.choice(OPENERS)}{thing} {problem}{rng.choice(CONTEXT)}"
        if rng.random() < 0.05:
            text += f" {CROSS[queue]}"
        label = rng.choice([q for q in PARTS if q != queue]) if rng.random() < 0.04 else queue
        rows.append({"ticket_id": f"TCK-{i + 1:05d}", "text": text[0].upper() + text[1:], "queue": label})
    return rows


if __name__ == "__main__":
    out = Path(__file__).parent / "tickets.csv"
    rows = generate()
    with out.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["ticket_id", "text", "queue"], lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(f"wrote {out.name}: {len(rows)} tickets")
