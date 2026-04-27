# tests/conftest.py
import csv
import datetime
from pathlib import Path

import pytest

from orderflow.models import Order


@pytest.fixture
def sample_orders() -> list[Order]:
    """Three orders covering USD, GBP, and a low-value order for filter testing."""
    return [
        Order("ORD-001", "C-100", 49.99, "USD", datetime.datetime(2024, 1, 15, 9, 0, 0), region="NA"),
        Order("ORD-002", "C-101", 5.00,  "USD", datetime.datetime(2024, 1, 15, 10, 0, 0)),
        Order("ORD-003", "C-102", 120.00, "GBP", datetime.datetime(2024, 1, 15, 11, 0, 0), region="EU"),
    ]


@pytest.fixture
def sample_csv(tmp_path: Path) -> Path:
    """Write sample_orders to a temporary CSV and return the path."""
    filepath = tmp_path / "orders.csv"
    fieldnames = ["order_id", "customer_id", "amount", "currency", "created_at", "region"]
    rows = [
        {"order_id": "ORD-001", "customer_id": "C-100", "amount": "49.99",
         "currency": "USD", "created_at": "2024-01-15T09:00:00", "region": "NA"},
        {"order_id": "ORD-002", "customer_id": "C-101", "amount": "5.00",
         "currency": "USD", "created_at": "2024-01-15T10:00:00", "region": ""},
        {"order_id": "ORD-003", "customer_id": "C-102", "amount": "120.00",
         "currency": "GBP", "created_at": "2024-01-15T11:00:00", "region": "EU"},
    ]
    with filepath.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    return filepath
