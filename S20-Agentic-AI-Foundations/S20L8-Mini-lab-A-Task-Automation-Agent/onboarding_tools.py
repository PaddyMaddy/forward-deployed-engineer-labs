"""Tools for the onboarding agent. Accounts and laptop requests go to ServiceNow (the local mock unless SN_INSTANCE_URL
is set); groups, VPN, calendar and outbox live in a local workspace/ folder so every run can be checked."""
from __future__ import annotations

import json
import os
import re
import shutil
from pathlib import Path
from typing import Literal

from langchain_core.tools import tool

HERE = Path(__file__).parent
WS = HERE / "workspace"
PROFILES = json.loads((HERE / "data" / "role_profiles.json").read_text())


def reset() -> None:
    shutil.rmtree(WS, ignore_errors=True)
    (WS / "outbox").mkdir(parents=True)
    for name, empty in (("it_state.json", {"groups": {}, "vpn": {}}), ("calendar.json", [])):
        (WS / name).write_text(json.dumps(empty))
    import mock_servicenow
    mock_servicenow.reset()


def sn():
    auth = (os.getenv("SN_USER", "paddy.admin"), os.getenv("SN_PASSWORD", "change-me-locally"))
    if os.getenv("SN_INSTANCE_URL"):
        import httpx
        return httpx.Client(base_url=os.environ["SN_INSTANCE_URL"], auth=auth, timeout=15)
    from fastapi.testclient import TestClient
    import mock_servicenow
    c = TestClient(mock_servicenow.app)
    c.auth = auth
    return c


def _load(name):
    return json.loads((WS / name).read_text())


def _save(name, data):
    (WS / name).write_text(json.dumps(data, indent=1))


def username_for(full_name: str) -> str:
    return re.sub(r"[^a-z]", "", full_name.split("(")[0].strip().lower().split()[0]) + ".sample"


@tool
def get_role_profile(role: str) -> str:
    """Get the onboarding profile of a role: groups, laptop model (or none) and VPN validity in days."""
    if role.lower() not in PROFILES:
        return f"Unknown role '{role}'. Known roles: {', '.join(PROFILES)}"
    return json.dumps({"role": role.lower(), **PROFILES[role.lower()]})


@tool
def create_account(full_name: str, role: str, start_date: str) -> str:
    """Create the user account in ServiceNow (sys_user). Returns the user name."""
    user = username_for(full_name)
    with sn() as c:
        r = c.post("/api/now/table/sys_user", json={"user_name": user, "name": full_name, "title": role,
                                                    "email": f"{user}@paddymaddy.com", "active": "true", "u_start_date": start_date})
    r.raise_for_status()
    return json.dumps({"user_name": user, "sys_id": r.json()["result"]["sys_id"]})


@tool
def add_to_groups(user_name: str, groups: list[str]) -> str:
    """Add a user to access groups."""
    allowed = {g for p in PROFILES.values() for g in p["groups"]}
    bad = [g for g in groups if g not in allowed]
    if bad:
        return f"Refused: unknown groups {bad}"
    st = _load("it_state.json")
    st["groups"][user_name] = sorted(set(st["groups"].get(user_name, [])) | set(groups))
    _save("it_state.json", st)
    return f"{user_name} is now in {st['groups'][user_name]}"


@tool
def order_laptop(user_name: str, model: Literal["standard", "developer"]) -> str:
    """Raise a laptop request ticket in ServiceNow."""
    with sn() as c:
        r = c.post("/api/now/table/incident", json={"short_description": f"New joiner laptop ({model}) for {user_name}",
                                                    "category": "Hardware", "priority": "4", "caller_id": user_name})
    r.raise_for_status()
    return f"Laptop request {r.json()['result']['number']} raised ({model})"


@tool
def grant_vpn(user_name: str, days: int) -> str:
    """Grant VPN access for a number of days (contractors: at most 90)."""
    if days > 365 or days < 1:
        return "Refused: days must be 1-365"
    st = _load("it_state.json")
    st["vpn"][user_name] = days
    _save("it_state.json", st)
    return f"VPN granted to {user_name} for {days} days"


@tool
def schedule_meeting(title: str, attendees: list[str], date: str) -> str:
    """Put a meeting on the shared calendar."""
    cal = _load("calendar.json")
    cal.append({"title": title, "attendees": attendees, "date": date})
    _save("calendar.json", cal)
    return f"Scheduled '{title}' on {date}"


@tool
def send_email(to: str, subject: str, body: str) -> str:
    """Send an email (written to workspace/outbox/). Needs a human approval first."""
    n = len(list((WS / "outbox").glob("*.json"))) + 1
    (WS / "outbox" / f"{n:03d}.json").write_text(json.dumps({"to": to, "subject": subject, "body": body}, indent=1))
    return f"Email to {to} queued as outbox/{n:03d}.json"


@tool
def search_policy(query: str) -> str:
    """Search the IT policies (laptop refresh, VPN)."""
    return "Laptops are refreshed every 3 years; contractor remote access expires after 90 days."


TOOLS = [get_role_profile, create_account, add_to_groups, order_laptop, grant_vpn, schedule_meeting, send_email, search_policy]


def verify(request: str) -> list[str]:
    """Postconditions of a finished onboarding job. Returns the list of problems (empty = done)."""
    m = re.search(r"Onboard (.+?) as (.+?) starting (\S+), manager (\w+)", request)
    name, role, date, manager = m.groups()
    user, prof, problems = username_for(name), PROFILES[role], []
    with sn() as c:
        if not c.get("/api/now/table/sys_user", params={"sysparm_query": f"user_name={user}"}).json()["result"]:
            problems.append("no account")
        laptops = c.get("/api/now/table/incident", params={"sysparm_query": f"caller_id={user}"}).json()["result"]
    st = _load("it_state.json")
    if st["groups"].get(user) != sorted(prof["groups"]):
        problems.append(f"groups {st['groups'].get(user)} != {sorted(prof['groups'])}")
    if bool(laptops) != bool(prof["laptop"]):
        problems.append("laptop request missing" if prof["laptop"] else "laptop ordered for a role without one")
    if st["vpn"].get(user) != prof["vpn_days"]:
        problems.append(f"vpn days {st['vpn'].get(user)} != {prof['vpn_days']}")
    if not any(user in e["attendees"] and manager in e["attendees"] and e["date"] == date for e in _load("calendar.json")):
        problems.append("no first-day meeting with the manager")
    if not any(json.loads(p.read_text())["to"] == f"{user}@paddymaddy.com" for p in (WS / "outbox").glob("*.json")):
        problems.append("no welcome email")
    return problems
