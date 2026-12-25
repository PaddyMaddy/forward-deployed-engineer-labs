"""Add the incident used in this demo to the ServiceNow mock (or print the curl for a real instance)."""
from enterprise_tools import servicenow

DEMO = {"number": "INC0010201", "short_description": "Orders stuck in 'pending' for Acme Retail (sample) since 06:00",
        "priority": "2", "state": "2", "caller_id": "maddy", "category": "Software"}


def seed() -> dict:
    with servicenow() as sn:
        r = sn.post("/api/now/table/incident", json=DEMO)
    r.raise_for_status()
    return r.json()["result"]


if __name__ == "__main__":
    print("created", seed()["number"])
