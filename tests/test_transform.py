# tests/test_transform.py
import datetime
import pytest

from orderflow.models import Order
from orderflow.transform import filter_by_min_value, normalize_currency


def _order(order_id: str, amount: float, currency: str = "USD") -> Order:
    return Order(
        order_id=order_id,
        customer_id="C-TEST",
        amount=amount,
        currency=currency,
        created_at=datetime.datetime(2024, 1, 15, 9, 0, 0),
    )


# ─── filter_by_min_value ─────────────────────────────────────────────────────

class TestFilterByMinValue:
    def test_removes_orders_below_threshold(self):
        orders = [_order("ORD-001", 49.99), _order("ORD-002", 5.00), _order("ORD-003", 120.00)]
        result = filter_by_min_value(orders, min_value=10.0)
        assert len(result) == 2
        assert all(o.amount >= 10.0 for o in result)

    def test_keeps_all_when_threshold_is_zero(self):
        orders = [_order("ORD-001", 49.99), _order("ORD-002", 5.00)]
        result = filter_by_min_value(orders, min_value=0.0)
        assert len(result) == 2

    def test_keeps_order_exactly_at_threshold(self):
        orders = [_order("ORD-001", 10.00)]
        result = filter_by_min_value(orders, min_value=10.0)
        assert len(result) == 1

    def test_returns_empty_list_when_input_is_empty(self):
        result = filter_by_min_value([], min_value=10.0)
        assert result == []

    def test_returns_empty_list_when_all_filtered(self):
        orders = [_order("ORD-001", 1.00), _order("ORD-002", 2.00)]
        result = filter_by_min_value(orders, min_value=100.0)
        assert result == []

    def test_does_not_mutate_input(self):
        orders = [_order("ORD-001", 5.00)]
        original_len = len(orders)
        filter_by_min_value(orders, min_value=100.0)
        assert len(orders) == original_len


# ─── normalize_currency ───────────────────────────────────────────────────────

class TestNormalizeCurrency:
    def test_converts_gbp_to_usd(self):
        orders = [_order("ORD-001", 100.00, "GBP")]
        result = normalize_currency(orders, target_currency="USD")
        assert result[0].currency == "USD"
        assert result[0].amount == round(100.00 * 1.27, 2)

    def test_usd_to_usd_is_unchanged(self):
        orders = [_order("ORD-001", 49.99, "USD")]
        result = normalize_currency(orders, target_currency="USD")
        assert result[0].amount == 49.99

    def test_converts_using_custom_fx_rates(self):
        custom_rates = {"USD": 1.0, "XYZ": 2.0}
        orders = [_order("ORD-001", 50.00, "XYZ")]
        result = normalize_currency(orders, target_currency="USD", fx_rates=custom_rates)
        assert result[0].amount == 100.00

    def test_output_currency_matches_target(self):
        orders = [_order("ORD-001", 100.00, "USD")]
        result = normalize_currency(orders, target_currency="GBP")
        assert result[0].currency == "GBP"

    def test_unknown_currency_raises_key_error(self):
        orders = [_order("ORD-001", 100.00, "JPY")]
        with pytest.raises(KeyError):
            normalize_currency(orders, target_currency="USD")

    def test_preserves_order_metadata(self):
        dt = datetime.datetime(2024, 3, 1, 12, 0, 0)
        o = Order("ORD-001", "C-100", 100.00, "GBP", dt, region="EU")
        result = normalize_currency([o], target_currency="USD")
        assert result[0].order_id == "ORD-001"
        assert result[0].customer_id == "C-100"
        assert result[0].created_at == dt
        assert result[0].region == "EU"
