"""Generate data/messages.csv: 600 sample messages (300 scam, 300 legitimate) that PaddyMaddy staff might receive.
Built from parts with a fixed seed. Every link uses example.com or .invalid, so nothing in it can resolve."""
import csv
import random
from pathlib import Path

SCAM = {
    "open": ["URGENT: ", "Dear customer, ", "Final notice: ", "Hi Paddy, ", "Security alert: ", "", "Congratulations! "],
    "hook": ["your mailbox is full and will be suspended", "your account shows unusual sign-in activity", "you have won a 500 USD gift voucher",
             "invoice PM-INV-7781 is overdue and service will stop", "your parcel is held until a 2.99 fee is paid",
             "I need you to buy gift cards for a client today, keep it confidential", "your password expires today",
             "a refund of 312.40 is waiting for you", "payroll could not process your salary", "your VPN certificate has been revoked"],
    "cta": ["verify now at http://paddymaddy-login.example.com/verify", "reply with the 6-digit code we just sent you",
            "click http://secure-update.invalid/acc to keep access", "send the card numbers to this address",
            "confirm your bank details at http://refunds.example.com/claim", "open the attached HTML file and sign in",
            "call +1 555 0100 and share your PIN"],
    "time": [" within 24 hours.", " immediately.", " before 5 PM.", " or lose access.", ".", " now!!"],
}
LEGIT = {
    "open": ["Hi team, ", "Hello Paddy, ", "Reminder: ", "FYI: ", "", "Good morning, "],
    "hook": ["the VPN gateway has planned maintenance tonight from 10:00 PM to 11:00 PM CT",
             "ticket INC0010042 about the printer on floor 3 is now resolved", "your invoice PM-INV-2210 for October is ready in the billing portal",
             "the all-hands meeting moved to Thursday 11:00 AM", "your laptop refresh is scheduled for next week",
             "your password expires in 7 days; change it in the self-service portal (IT never asks for your password)",
             "the new expense policy is on the intranet", "Maddy shared the Q4 roadmap in the team folder",
             "the HR portal will be read-only during the upgrade on Saturday", "your parcel from the office supplies vendor was delivered to reception"],
    "cta": ["no action needed", "see paddymaddy.com/it/status for updates", "reply here if anything is still wrong",
            "questions go to the service desk as usual", "the calendar invite has the details", "details are on the intranet page"],
    "time": [".", ". Thanks!", ". Regards, IT", ". Have a good day.", "."],
}


def build(parts: dict, rng: random.Random) -> str:
    return f"{rng.choice(parts['open'])}{rng.choice(parts['hook'])}; {rng.choice(parts['cta'])}{rng.choice(parts['time'])}"


def generate(n_each: int = 300, seed: int = 5) -> list[dict]:
    rng = random.Random(seed)
    rows = [{"text": build(SCAM, rng), "label": "scam"} for _ in range(n_each)] + [{"text": build(LEGIT, rng), "label": "legit"} for _ in range(n_each)]
    rng.shuffle(rows)
    return [{"message_id": f"MSG-{i + 1:04d}", **r} for i, r in enumerate(rows)]


if __name__ == "__main__":
    out = Path(__file__).parent / "messages.csv"
    rows = generate()
    with out.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["message_id", "text", "label"], lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(f"wrote {out.name}: {len(rows)} messages")
