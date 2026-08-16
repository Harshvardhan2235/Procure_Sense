"""
Creates the schema and seeds synthetic procurement data into PostgreSQL.

Run:
    python seed_data.py
"""
import random
from datetime import date, timedelta

import numpy as np
from faker import Faker
from sqlalchemy import text

from db import engine

fake = Faker()
Faker.seed(42)
random.seed(42)
np.random.seed(42)

N_SUPPLIERS = 80
N_PURCHASES = 1500
BATCH_SIZE = 250

CATEGORIES = ["Office Supplies", "IT Equipment", "Raw Materials",
              "Logistics", "Packaging", "MRO", "Professional Services"]
DEPARTMENTS = ["Operations", "IT", "Manufacturing", "Marketing", "Finance", "R&D"]
ITEMS_BY_CATEGORY = {
    "Office Supplies": ["Paper", "Toner", "Desk Chair", "Stationery Kit"],
    "IT Equipment": ["Laptop", "Monitor", "Server Rack", "Network Switch"],
    "Raw Materials": ["Steel Sheet", "Plastic Resin", "Aluminum Rod", "Copper Wire"],
    "Logistics": ["Freight Service", "Warehouse Pallet", "Shipping Container"],
    "Packaging": ["Cardboard Box", "Bubble Wrap", "Pallet Wrap", "Label Roll"],
    "MRO": ["Lubricant", "Bearing", "Filter", "Safety Gear"],
    "Professional Services": ["Consulting Hours", "Audit Service", "Training Session"],
}


def run_schema():
    with engine.begin() as conn:
        with open("schema.sql") as f:
            conn.execute(text(f.read()))
    print("Schema created.")


def seed_suppliers(conn):
    """
    Each supplier gets a hidden 'quality tier' that drives their simulated
    on-time rate and price consistency. This tier is NOT stored in the DB —
    it only exists here to generate realistic, separable synthetic data for
    the ML pipeline to later learn from purchase-level features.
    """
    suppliers = []
    for i in range(N_SUPPLIERS):
        tier = np.random.choice(["good", "average", "poor"], p=[0.35, 0.4, 0.25])
        suppliers.append({
            "name": fake.company(),
            "category": random.choice(CATEGORIES),
            "tier": tier,
        })

    conn.execute(
        text("INSERT INTO suppliers (name, category) VALUES (:name, :category)"),
        [{"name": s["name"], "category": s["category"]} for s in suppliers],
    )
    ids = conn.execute(text("SELECT supplier_id, name FROM suppliers ORDER BY supplier_id")).fetchall()
    for row, s in zip(ids, suppliers):
        s["supplier_id"] = row.supplier_id
    return suppliers


def seed_purchases(conn, suppliers):
    tier_profile = {
        "good":    {"on_time_p": 0.95, "price_std": 0.05},
        "average": {"on_time_p": 0.80, "price_std": 0.15},
        "poor":    {"on_time_p": 0.55, "price_std": 0.35},
    }

    rows = []
    start_date = date.today() - timedelta(days=365)
    for _ in range(N_PURCHASES):
        supplier = random.choice(suppliers)
        profile = tier_profile[supplier["tier"]]
        category = supplier["category"]
        item = random.choice(ITEMS_BY_CATEGORY[category])

        base_price = {
            "Office Supplies": 150, "IT Equipment": 1200, "Raw Materials": 800,
            "Logistics": 600, "Packaging": 200, "MRO": 300, "Professional Services": 2000,
        }[category]
        amount = max(10, np.random.normal(base_price, base_price * profile["price_std"]))

        promised_days = random.choice([3, 5, 7, 10, 14])
        on_time = np.random.rand() < profile["on_time_p"]
        delivery_days = promised_days if on_time else promised_days + random.randint(1, 10)

        order_date = start_date + timedelta(days=random.randint(0, 365))

        rows.append({
            "supplier_id": supplier["supplier_id"],
            "item": item,
            "amount": round(float(amount), 2),
            "department": random.choice(DEPARTMENTS),
            "order_date": order_date,
            "delivery_days": int(delivery_days),
            "promised_days": int(promised_days),
            "on_time": bool(on_time),
        })

    insert_stmt = text("""
        INSERT INTO purchases
            (supplier_id, item, amount, department, order_date, delivery_days, promised_days, on_time)
        VALUES
            (:supplier_id, :item, :amount, :department, :order_date, :delivery_days, :promised_days, :on_time)
    """)

    for i in range(0, len(rows), BATCH_SIZE):
        batch = rows[i:i + BATCH_SIZE]
        conn.execute(insert_stmt, batch)
        print(f"  inserted {min(i + BATCH_SIZE, len(rows))}/{len(rows)} purchases...")


def main():
    run_schema()
    with engine.begin() as conn:
        suppliers = seed_suppliers(conn)
        print(f"Seeded {len(suppliers)} suppliers.")
        seed_purchases(conn, suppliers)
        print(f"Seeded {N_PURCHASES} purchases.")
    print("Done.")


if __name__ == "__main__":
    main()