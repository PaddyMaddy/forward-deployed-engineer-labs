"""invoice_report.py after refactoring: same output, but each reason to change lives in one place.

S: loading, tax, formatting and notifying are separate.   O: a new region = a new TaxRule, no edits elsewhere.
L: every TaxRule can stand in for another.               I: Notifier asks for one method only.
D: build_report() depends on the Notifier protocol, not on smtplib.
"""
from __future__ import annotations

import csv
import smtplib
from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path
from typing import Protocol


@dataclass(frozen=True)
class Invoice:
    invoice_id: str
    customer: str
    region: str
    amount: Decimal
    email: str


class InvoiceRepository(Protocol):
    def all(self) -> list[Invoice]: ...


class CsvInvoices:
    def __init__(self, path: Path):
        self.path = path

    def all(self) -> list[Invoice]:
        with self.path.open(encoding="utf-8", newline="") as fh:
            return [Invoice(r["invoice_id"], r["customer"], r["region"], Decimal(r["amount"]), r["email"])
                    for r in csv.DictReader(fh)]


# Strategy pattern: one small class per tax regime, chosen from a registry.
class TaxRule(Protocol):
    def tax(self, amount: Decimal) -> Decimal: ...


@dataclass(frozen=True)
class FlatRate:
    rate: Decimal

    def tax(self, amount: Decimal) -> Decimal:
        return amount * self.rate


# Sample rates for the exercise, not tax advice: US state base sales-tax rates only (local rates add more), DE = VAT.
TAX_RULES: dict[str, TaxRule] = {
    "US-TX": FlatRate(Decimal("0.0625")),
    "US-WA": FlatRate(Decimal("0.065")),
    "US-OR": FlatRate(Decimal("0")),
    "DE": FlatRate(Decimal("0.19")),
}
NO_TAX = FlatRate(Decimal("0"))


def money(x: Decimal) -> Decimal:
    return x.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


class Notifier(Protocol):
    def send(self, to: str, message: str) -> None: ...


class SmtpNotifier:
    def __init__(self, host: str = "localhost", sender: str = "billing@paddymaddy.com"):
        self.host, self.sender = host, sender

    def send(self, to: str, message: str) -> None:
        with smtplib.SMTP(self.host) as s:
            s.sendmail(self.sender, to, message)


def build_report(repo: InvoiceRepository, notifier: Notifier | None = None) -> str:
    lines, total = [], Decimal("0")
    for inv in repo.all():
        gross = money(inv.amount + TAX_RULES.get(inv.region, NO_TAX).tax(inv.amount))
        total += gross
        lines.append(f"{inv.invoice_id} {inv.customer} {gross:.2f}")
        if notifier:
            notifier.send(inv.email, f"Your invoice total is {gross:.2f}")
    lines.append(f"TOTAL {total:.2f}")
    return "\n".join(lines)


if __name__ == "__main__":
    print(build_report(CsvInvoices(Path("invoices.csv"))))
