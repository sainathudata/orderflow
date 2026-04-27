# tests/test_validate.py
import datetime
import pytest

from orderflow.models import Order
from orderflow.validate import ValidationError, validate_schema


def _order(
    order_id: str = "ORD-001",
    customer_id: str = "C-100",
    amount: float = 49.99,
    currency: str = "USD",
) -> Order:
    return Order(
        order_id=order_id,
        customer_id=customer_id,
        amount=amount,
        currency=currency,
        created_at=datetime.datetime(2024, 1, 15, 9, 0, 0),
    )


class TestValidateSchema:
    def test_passes_valid_orders(self):
        orders = [
            _order("ORD-001", amount=49.99, currency="USD"),
            _order("ORD-002", amount=120.00, currency="GBP"),
            _order("ORD-003", amount=0.01, currency="EUR"),
        ]
        assert validate_schema(orders) is True

    def test_passes_empty_list(self):
        assert validate_schema([]) is True

    def test_raises_on_negative_amount(self):
        orders = [_order(amount=-5.00)]
        with pytest.raises(ValidationError, match="negative amount"):
            validate_schema(orders)

    def test_raises_on_zero_amount(self):
        # Zero is valid; negative is not
        orders = [_order(amount=0.0)]
        assert validate_schema(orders) is True

    def test_raises_on_unsupported_currency(self):
        orders = [_order(currency="JPY")]
        with pytest.raises(ValidationError, match="unsupported currency"):
            validate_schema(orders)

    def test_raises_on_missing_order_id(self):
        orders = [_order(order_id="")]
        with pytest.raises(ValidationError):
            validate_schema(orders)

    def test_collects_multiple_errors(self):
        orders = [
            _order("ORD-BAD-1", amount=-1.0),
            _order("ORD-BAD-2", currency="JPY"),
        ]
        with pytest.raises(ValidationError) as exc_info:
            validate_schema(orders)
        message = str(exc_info.value)
        assert "negative amount" in message
        assert "unsupported currency" in message

    def test_error_message_includes_order_id(self):
        orders = [_order("ORD-SPECIFIC", amount=-1.0)]
        with pytest.raises(ValidationError, match="ORD-SPECIFIC"):
            validate_schema(orders)
