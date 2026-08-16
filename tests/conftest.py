"""
Shared pytest fixtures. Tests run against the same Postgres database
configured in .env — they create their own isolated rows and clean up
after themselves, so they're safe to run against a dev DB.
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest
from sqlalchemy import text

from db import engine


@pytest.fixture(scope="session", autouse=True)
def ensure_schema():
    """Make sure the schema exists before any test runs."""
    with open(os.path.join(os.path.dirname(__file__), "..", "schema.sql")) as f:
        schema_sql = f.read()
    # Only run if tables don't already exist with data; tests below manage
    # their own fixture rows, so we just ensure structure is present.
    with engine.connect() as conn:
        exists = conn.execute(text(
            "SELECT EXISTS (SELECT FROM information_schema.tables WHERE table_name = 'suppliers')"
        )).scalar()
    if not exists:
        with engine.begin() as conn:
            conn.execute(text(schema_sql))
    yield


@pytest.fixture
def fixture_supplier(ensure_schema):
    """Insert one supplier + a handful of purchases with known values, then clean up."""
    with engine.begin() as conn:
        supplier_id = conn.execute(
            text("INSERT INTO suppliers (name, category) VALUES ('Test Supplier Co', 'IT Equipment') RETURNING supplier_id")
        ).scalar()

        # 10 purchases: 9 on-time, 1 late, consistent pricing -> should be labeled reliable
        rows = [
            {"supplier_id": supplier_id, "item": "Laptop", "amount": 1000.0,
             "department": "IT", "order_date": "2025-01-0" + str(i % 9 + 1),
             "delivery_days": 5, "promised_days": 5, "on_time": i != 0}
            for i in range(10)
        ]
        conn.execute(
            text("""INSERT INTO purchases
                     (supplier_id, item, amount, department, order_date, delivery_days, promised_days, on_time)
                     VALUES (:supplier_id, :item, :amount, :department, :order_date, :delivery_days, :promised_days, :on_time)"""),
            rows,
        )

    yield supplier_id

    with engine.begin() as conn:
        conn.execute(text("DELETE FROM supplier_scores WHERE supplier_id = :id"), {"id": supplier_id})
        conn.execute(text("DELETE FROM purchases WHERE supplier_id = :id"), {"id": supplier_id})
        conn.execute(text("DELETE FROM suppliers WHERE supplier_id = :id"), {"id": supplier_id})
