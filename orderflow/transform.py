# orderflow/transform.py
from .models import Order

# Static FX rates relative to USD.
# In production, replace with a live rates API or a config-injected mapping.
_FX_TO_USD: dict[str, float] = {
    "USD": 1.00,
    "GBP": 1.27,
    "EUR": 1.08,
    "CAD": 0.74,
}


def filter_by_min_value(orders: list[Order], min_value: float) -> list[Order]:
    """Return only orders where amount >= min_value."""
    return [o for o in orders if o.amount >= min_value]


def normalize_currency(
    orders: list[Order],
    target_currency: str = "USD",
    fx_rates: dict[str, float] | None = None,
) -> list[Order]:
    """
    Convert all order amounts to target_currency.

    fx_rates maps currency code -> USD equivalent (e.g. {"GBP": 1.27}).
    Defaults to the module-level _FX_TO_USD table.
    Raises KeyError if a currency has no known rate.
    """
    rates = fx_rates if fx_rates is not None else _FX_TO_USD
    target_rate = rates[target_currency]

    result: list[Order] = []
    for o in orders:
        source_rate = rates[o.currency]
        # Convert: source -> USD -> target
        converted = round(o.amount * source_rate / target_rate, 2)
        result.append(
            Order(
                order_id=o.order_id,
                customer_id=o.customer_id,
                amount=converted,
                currency=target_currency,
                created_at=o.created_at,
                region=o.region,
            )
        )
    return result
