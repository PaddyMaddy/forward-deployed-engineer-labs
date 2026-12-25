"""Score an application portfolio, choose a strategy per application, and plan dependency-aware migration waves.

Value  (1-5) = weighted criticality and business value.
Health (1-5) = technical health, lowered when vendor support has ended or ends within 12 months, or knowledge is thin.
TIME quadrant (Gartner): Invest (high value, good health), Migrate (high value, poor health),
Tolerate (low value, good health), Eliminate (low value, poor health).
Strategy (the AWS "7 Rs" names): Retire, Retain, Rehost, Relocate, Repurchase, Replatform, Refactor.
"""
from __future__ import annotations

import csv
import json
from dataclasses import dataclass, field
from datetime import date
from graphlib import TopologicalSorter
from pathlib import Path


@dataclass
class App:
    app_id: str
    name: str
    platform: str
    criticality: int
    value_raw: int
    tech_health: int
    cost: int
    users: int
    support_end: date | None
    knowledge: int
    change: str
    sensitivity: str
    depends_on: list[str] = field(default_factory=list)
    value: float = 0
    health: float = 0
    quadrant: str = ""
    strategy: str = ""
    why: str = ""


def load(path: Path) -> list[App]:
    with path.open(newline="", encoding="utf-8") as fh:
        return [App(r["app_id"], r["name"], r["platform"], int(r["business_criticality"]), int(r["business_value"]),
                    int(r["tech_health"]), int(r["annual_cost_usd"]), int(r["users"]),
                    date.fromisoformat(r["support_end"]) if r["support_end"] else None, int(r["team_knowledge"]),
                    r["change_frequency"], r["data_sensitivity"], [d for d in r["depends_on"].split(";") if d])
                for r in csv.DictReader(fh)]


def score(apps: list[App], w: dict) -> None:
    today = date.fromisoformat(w["today"])
    for a in apps:
        a.value = round(w["value"]["business_criticality"] * a.criticality + w["value"]["business_value"] * a.value_raw, 2)
        h = a.tech_health
        if a.support_end and a.support_end <= today:
            h -= w["health_penalties"]["support_ended"]
        elif a.support_end and (a.support_end - today).days <= 365:
            h -= w["health_penalties"]["support_ends_within_12_months"]
        if a.knowledge <= 1:
            h -= w["health_penalties"]["low_team_knowledge"]
        a.health = max(1.0, round(float(h), 2))
        high_value, good_health = a.value >= 3, a.health >= 3
        a.quadrant = {(True, True): "Invest", (True, False): "Migrate", (False, True): "Tolerate", (False, False): "Eliminate"}[(high_value, good_health)]
        a.strategy, a.why = strategy(a)


def strategy(a: App) -> tuple[str, str]:
    p = a.platform.lower()
    if a.quadrant == "Eliminate" and a.users < 1000:
        return "Retire", "low value, poor health, few users: switch off after a data-retention check"
    if a.quadrant == "Eliminate":
        return "Repurchase", "commodity need with many users: replace with a SaaS product"
    if a.quadrant in ("Invest", "Tolerate"):
        return ("Rehost" if "vmware" in p else "Retain"), "healthy: keep it; move as-is if it sits on VMware"
    if "cobol" in p or "z/os" in p:
        return "Refactor", "core value locked in COBOL with little knowledge left: refactor incrementally (strangler) with AI-assisted analysis"
    if "oracle forms" in p:
        return "Repurchase", "low-code reporting need: replace with a BI / reporting product"
    if ".net framework" in p or "java 8" in p or "java 6" in p:
        return "Replatform", "upgrade the runtime/framework and move to managed containers"
    if "sql server 2014" in p:
        return "Replatform", "move the database to a supported managed engine"
    return "Refactor", "high value, poor health"


def waves(apps: list[App], capacity: int) -> list[list[str]]:
    """Waves for the apps that MOVE (rehost, relocate, replatform, repurchase): a dependency moves in an earlier wave.
    Retire/Retain apps do not move; Refactor apps run as a separate incremental program (strangler fig) and stay
    in place meanwhile, so dependencies on them count as satisfied."""
    moving = {a.app_id: a for a in apps if a.strategy in ("Rehost", "Relocate", "Replatform", "Repurchase")}
    graph = {i: [d for d in moving[i].depends_on if d in moving] for i in moving}
    ts = TopologicalSorter(graph)
    ts.prepare()
    plan: list[list[str]] = []
    while ts.is_active():
        ready = sorted(ts.get_ready(), key=lambda i: (moving[i].value, -moving[i].health))   # quick, low-risk wins first
        for k in range(0, len(ready), capacity):
            plan.append(ready[k:k + capacity])
        ts.done(*ready)
    return plan


def to_xlsx(apps: list[App], plan: list[list[str]], path: Path) -> None:
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill
    wb = Workbook()
    ws = wb.active
    ws.title = "Portfolio"
    head = ["App", "Name", "Platform", "Value", "Health", "TIME", "Strategy", "Why", "Annual cost (USD)"]
    ws.append(head)
    fills = {"Invest": "C6EFCE", "Migrate": "FFEB9C", "Tolerate": "DDEBF7", "Eliminate": "F8CBAD"}
    for a in sorted(apps, key=lambda a: (-a.value, a.health)):
        ws.append([a.app_id, a.name, a.platform, a.value, a.health, a.quadrant, a.strategy, a.why, a.cost])
        ws.cell(ws.max_row, 6).fill = PatternFill("solid", fgColor=fills[a.quadrant])
    for c in ws[1]:
        c.font = Font(bold=True)
    ws.freeze_panes = "A2"
    w2 = wb.create_sheet("Waves")
    w2.append(["Wave", "App", "Name", "Strategy"])
    by_id = {a.app_id: a for a in apps}
    for n, wave in enumerate(plan, 1):
        for i in wave:
            w2.append([n, i, by_id[i].name, by_id[i].strategy])
    path.parent.mkdir(parents=True, exist_ok=True)
    wb.save(path)


def main() -> None:
    here = Path(__file__).resolve().parent
    w = json.loads((here / "config" / "scoring_weights.json").read_text())
    apps = load(here / "data" / "app_portfolio.csv")
    score(apps, w)
    print(f"{'App':<7}{'Name':<34}{'Value':>6}{'Health':>7}  {'TIME':<10}{'Strategy'}")
    for a in sorted(apps, key=lambda a: (-a.value, a.health)):
        print(f"{a.app_id:<7}{a.name:<34}{a.value:>6}{a.health:>7}  {a.quadrant:<10}{a.strategy}")
    plan = waves(apps, w["wave_capacity"])
    for n, wave in enumerate(plan, 1):
        print(f"Wave {n}: {', '.join(wave)}")
    print("Refactor program (incremental, strangler fig):", ", ".join(a.app_id for a in apps if a.strategy == "Refactor"))
    print("Retire after data-retention check:", ", ".join(a.app_id for a in apps if a.strategy == "Retire"))
    to_xlsx(apps, plan, here / "out" / "portfolio_assessment.xlsx")
    print("written out/portfolio_assessment.xlsx")


if __name__ == "__main__":
    main()
