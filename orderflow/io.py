# orderflow/io.py
import csv
import datetime
from pathlib import Path

from .models import Order

_DATETIME_FORMAT = "%Y-%m-%dT%H:%M:%S"
_FIELDNAMES = ["order_id", "customer_id", "amount", "currency", "created_at", "region"]


def load_orders(filepath: str | Path) -> list[Order]:
    """
    Read orders from a CSV file.

    Expected columns: order_id, customer_id, amount, currency, created_at, region.
    created_at must be ISO-8601 format: YYYY-MM-DDTHH:MM:SS.
    region is optional and may be empty.
    """
    orders: list[Order] = []
    path = Path(filepath)

    with path.open(newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        for row_num, row in enumerate(reader, start=2):  # start=2 because row 1 is header
            try:
                orders.append(
                    Order(
                        order_id=row["order_id"].strip(),
                        customer_id=row["customer_id"].strip(),
                        amount=float(row["amount"]),
                        currency=row["currency"].strip().upper(),
                        created_at=datetime.datetime.strptime(
                            row["created_at"].strip(), _DATETIME_FORMAT
                        ),
                        region=row.get("region", "").strip() or None,
                    )
                )
            except (KeyError, ValueError) as exc:
                raise ValueError(f"Row {row_num} is malformed: {exc}") from exc

    return orders


def write_orders(orders: list[Order], filepath: str | Path) -> None:
    """
    Write orders to a CSV file.

    Overwrites the file if it already exists.
    """
    path = Path(filepath)
    with path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=_FIELDNAMES)
        writer.writeheader()
        for o in orders:
            writer.writerow(
                {
                    "order_id": o.order_id,
                    "customer_id": o.customer_id,
                    "amount": o.amount,
                    "currency": o.currency,
                    "created_at": o.created_at.strftime(_DATETIME_FORMAT),
                    "region": o.region or "",
                }
            )
