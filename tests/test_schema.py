from sqlalchemy import text
from db import engine


def test_tables_exist():
    with engine.connect() as conn:
        tables = conn.execute(text(
            "SELECT table_name FROM information_schema.tables WHERE table_schema = 'public'"
        )).scalars().all()
    for expected in ("suppliers", "purchases", "supplier_scores"):
        assert expected in tables


def test_fixture_supplier_inserted(fixture_supplier):
    with engine.connect() as conn:
        count = conn.execute(
            text("SELECT COUNT(*) FROM purchases WHERE supplier_id = :id"),
            {"id": fixture_supplier},
        ).scalar()
    assert count == 10


def test_foreign_key_enforced():
    """Inserting a purchase with a non-existent supplier_id must fail."""
    with engine.connect() as conn:
        with conn.begin():
            try:
                conn.execute(
                    text("""INSERT INTO purchases
                             (supplier_id, item, amount, department, order_date, delivery_days, promised_days, on_time)
                             VALUES (999999, 'Ghost Item', 10.0, 'IT', '2025-01-01', 5, 5, true)"""),
                )
                raised = False
            except Exception:
                raised = True
                conn.rollback()
    assert raised, "Expected a foreign key violation for a non-existent supplier_id"
