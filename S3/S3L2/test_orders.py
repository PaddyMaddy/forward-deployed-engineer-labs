from pathlib import Path

import pytest

from orders import BadOrder, load_orders, order_total, summarize, write_reports

ORDERS = load_orders(Path(__file__).parent / "data" / "orders.json")


def test_summary_counts_only_valid_paid_orders():
    s = summarize(ORDERS)
    assert s["orders"] == 3
    assert s["revenue"] == pytest.approx(2 * 49.99 + 24.99 + 229.99 + 10 * 45.99)
    assert s["customers"] == ["Acme Retail (sample)", "Maddy", "Paddy"]
    assert s["rejected"] == [{"id": "PM-1005", "reason": "PM-1005: quantity 'two' for MS-02 is not a positive whole number"}]
    assert list(s["revenue_by_city"]) == ["Seattle", "Denver", "Austin"]
    assert s["top_sku"] == "KB-01"


def test_bad_quantity_raises_with_order_id():
    with pytest.raises(BadOrder) as e:
        order_total({"id": "X1", "items": [{"sku": "A", "qty": 0, "price": 1}]})
    assert e.value.order_id == "X1"


def test_reports_are_written(tmp_path):
    write_reports(summarize(ORDERS), tmp_path)
    assert (tmp_path / "revenue_by_city.csv").read_text().splitlines()[0] == "city,revenue_usd"
