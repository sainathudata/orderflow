# orderflow/validate.py
from .models import Order

SUPPORTED_CURRENCIES = {"USD", "GBP", "EUR", "CAD"}


class ValidationError(Exception):
    """Raised when one or more orders fail schema validation."""
    pass


def validate_schema(orders: list[Order]) -> bool:
    """
    Validate a list of orders against the expected schema.

    Raises ValidationError listing all violations found.
    Returns True if all orders are valid.
    """
    errors: list[str] = []

    for o in orders:
        if not o.order_id:
            errors.append(f"order missing order_id (customer_id={o.customer_id})")
        if not o.customer_id:
            errors.append(f"{o.order_id}: missing customer_id")
        if o.amount < 0:
            errors.append(f"{o.order_id}: negative amount {o.amount}")
        if o.currency not in SUPPORTED_CURRENCIES:
            errors.append(
                f"{o.order_id}: unsupported currency '{o.currency}' "
                f"(expected one of {sorted(SUPPORTED_CURRENCIES)})"
            )

    if errors:
        raise ValidationError(
            f"{len(errors)} validation error(s):\n" + "\n".join(f"  - {e}" for e in errors)
        )

    return True
