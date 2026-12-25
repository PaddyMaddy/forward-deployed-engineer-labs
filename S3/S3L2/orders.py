"""Python core in one small job: read orders, validate them, summarize them, write a report.

Shows: lists, dicts, sets, comprehensions, functions with keyword arguments, files, JSON and CSV, and errors.
"""
from __future__ import annotations

import csv
import json
from collections import Counter, defaultdict
from pathlib import Path


class BadOrder(ValueError):
    """An order we cannot use; carries the order id so the report can name it."""

    def __init__(self, order_id: str, reason: str):
        super().__init__(f"{order_id}: {reason}")
        self.order_id = order_id


def load_orders(path: Path) -> list[dict]:
    with path.open(encoding="utf-8") as fh:
        return json.load(fh)


def order_total(order: dict) -> float:
    total = 0.0
    for item in order["items"]:
        qty, price = item["qty"], item["price"]
        if not isinstance(qty, int) or qty <= 0:
            raise BadOrder(order["id"], f"quantity {qty!r} for {item['sku']} is not a positive whole number")
        total += qty * price
    return round(total, 2)


def summarize(orders: list[dict], *, status: str = "paid") -> dict:
    good, rejected = [], []
    for o in orders:
        if o["status"] != status:
            continue
        try:
            good.append({**o, "total": order_total(o)})
        except BadOrder as e:
            rejected.append({"id": o["id"], "reason": str(e)})
    by_city: dict[str, float] = defaultdict(float)
    for o in good:
        by_city[o["city"]] += o["total"]
    skus = Counter(i["sku"] for o in good for i in o["items"])
    return {
        "orders": len(good),
        "revenue": round(sum(o["total"] for o in good), 2),
        "customers": sorted({o["customer"] for o in good}),
        "revenue_by_city": dict(sorted(by_city.items(), key=lambda kv: kv[1], reverse=True)),
        "top_sku": skus.most_common(1)[0][0] if skus else None,
        "rejected": rejected,
    }


def write_reports(summary: dict, out_dir: Path) -> None:
    out_dir.mkdir(exist_ok=True)
    (out_dir / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    with (out_dir / "revenue_by_city.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["city", "revenue_usd"])
        w.writerows(summary["revenue_by_city"].items())


if __name__ == "__main__":
    s = summarize(load_orders(Path("data/orders.json")))
    write_reports(s, Path("out"))
    print(json.dumps(s, indent=2))
