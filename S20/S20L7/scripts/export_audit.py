"""Allowlisted maintenance script: writes an audit CSV of the directory into the sandbox."""
import csv
import json
import sys

users = json.load(open("directory.json"))["users"]
with open("audit.csv", "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["user", "enabled", "vpn"])
    for u, d in sorted(users.items()):
        w.writerow([u, d["enabled"], d["vpn"]])
print(f"audit.csv written with {len(users)} users", file=sys.stdout)
