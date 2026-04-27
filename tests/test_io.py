# tests/test_io.py
import csv
import datetime
import tempfile
from pathlib import Path

import pytest

from orderflow.io import load_orders, write_orders
from orderflow.models import Order


def _write_csv(path: Path, rows: list[dict]) -> None:
    fieldnames = ["order_id", "customer_id", "amount", "currency", "created_at", "region"]
    with path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


_SAMPLE_ROWS = [
    {
        "order_id": "ORD-001",
        "customer_id": "C-100",
        "amount": "49.99",
        "currency": "USD",
        "created_at": "2024-01-15T09:00:00",
        "region": "NA",
    },
    {
        "order_id": "ORD-002",
        "customer_id": "C-101",
        "amount": "120.00",
        "currency": "GBP",
        "created_at": "2024-01-15T10:00:00",
        "region": "",
    },
]


class TestLoadOrders:
    def test_loads_correct_number_of_orders(self, tmp_path):
        csv_file = tmp_path / "orders.csv"
        _write_csv(csv_file, _SAMPLE_ROWS)
        orders = load_orders(csv_file)
        assert len(orders) == 2

    def test_parses_amount_as_float(self, tmp_path):
        csv_file = tmp_path / "orders.csv"
        _write_csv(csv_file, _SAMPLE_ROWS)
        orders = load_orders(csv_file)
        assert isinstance(orders[0].amount, float)
        assert orders[0].amount == 49.99

    def test_parses_datetime(self, tmp_path):
        csv_file = tmp_path / "orders.csv"
        _write_csv(csv_file, _SAMPLE_ROWS)
        orders = load_orders(csv_file)
        assert orders[0].created_at == datetime.datetime(2024, 1, 15, 9, 0, 0)

    def test_empty_region_becomes_none(self, tmp_path):
        csv_file = tmp_path / "orders.csv"
        _write_csv(csv_file, _SAMPLE_ROWS)
        orders = load_orders(csv_file)
        assert orders[1].region is None

    def test_non_empty_region_is_preserved(self, tmp_path):
        csv_file = tmp_path / "orders.csv"
        _write_csv(csv_file, _SAMPLE_ROWS)
        orders = load_orders(csv_file)
        assert orders[0].region == "NA"

    def test_raises_on_malformed_amount(self, tmp_path):
        bad_rows = [dict(_SAMPLE_ROWS[0], amount="not_a_number")]
        csv_file = tmp_path / "bad.csv"
        _write_csv(csv_file, bad_rows)
        with pytest.raises(ValueError, match="Row 2 is malformed"):
            load_orders(csv_file)

    def test_raises_on_bad_datetime(self, tmp_path):
        bad_rows = [dict(_SAMPLE_ROWS[0], created_at="15-01-2024")]
        csv_file = tmp_path / "bad.csv"
        _write_csv(csv_file, bad_rows)
        with pytest.raises(ValueError, match="Row 2 is malformed"):
            load_orders(csv_file)


class TestWriteOrders:
    def _make_orders(self) -> list[Order]:
        return [
            Order("ORD-001", "C-100", 49.99, "USD", datetime.datetime(2024, 1, 15, 9, 0, 0), "NA"),
            Order("ORD-002", "C-101", 120.00, "GBP", datetime.datetime(2024, 1, 15, 10, 0, 0), None),
        ]

    def test_write_then_reload_produces_same_data(self, tmp_path):
        out_file = tmp_path / "out.csv"
        original = self._make_orders()
        write_orders(original, out_file)
        reloaded = load_orders(out_file)

        assert len(reloaded) == len(original)
        for orig, rel in zip(original, reloaded):
            assert orig.order_id == rel.order_id
            assert orig.amount == rel.amount
            assert orig.currency == rel.currency
            assert orig.created_at == rel.created_at
            assert orig.region == rel.region

    def test_creates_output_file(self, tmp_path):
        out_file = tmp_path / "out.csv"
        write_orders(self._make_orders(), out_file)
        assert out_file.exists()

    def test_overwrites_existing_file(self, tmp_path):
        out_file = tmp_path / "out.csv"
        write_orders(self._make_orders(), out_file)
        write_orders([self._make_orders()[0]], out_file)  # write just 1 order
        reloaded = load_orders(out_file)
        assert len(reloaded) == 1
