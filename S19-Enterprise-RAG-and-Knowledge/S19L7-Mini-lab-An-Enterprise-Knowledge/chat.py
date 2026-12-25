"""Ask the copilot from the terminal: python chat.py --user paddy@paddymaddy.com "How many days of annual leave do I get?" """
import json
import sys
from pathlib import Path

from copilot import Copilot

users = json.loads((Path(__file__).parent / "data" / "users.json").read_text())
user = sys.argv[sys.argv.index("--user") + 1] if "--user" in sys.argv else "paddy@paddymaddy.com"
question = [a for a in sys.argv[1:] if a not in ("--user", user)][-1]
r = Copilot().ask(question, users[user]["groups"])
print("trace:", " | ".join(r["trace"]))
print("answer:", r["answer"])
for c in r["citations"]:
    print("  ", json.dumps(c))
