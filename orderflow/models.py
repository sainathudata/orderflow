# orderflow/models.py
from dataclasses import dataclass
from typing import Optional
import datetime


@dataclass
class Order:
    """A single order record parsed from a CSV row."""

    order_id: str
    customer_id: str
    amount: float
    currency: str
    created_at: datetime.datetime
    region: Optional[str] = None
