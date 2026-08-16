"""
Spending trend analytics — real SQL joins across purchases + suppliers.
Each function returns a pandas DataFrame ready for the dashboard.
"""
import pandas as pd
from sqlalchemy import text

from db import engine


def spend_by_category(conn=None) -> pd.DataFrame:
    query = text("""
        SELECT s.category, ROUND(SUM(p.amount), 2) AS total_spend, COUNT(*) AS order_count
        FROM purchases p
        JOIN suppliers s ON s.supplier_id = p.supplier_id
        GROUP BY s.category
        ORDER BY total_spend DESC
    """)
    return pd.read_sql(query, conn or engine)


def monthly_spend_trend(conn=None) -> pd.DataFrame:
    query = text("""
        SELECT DATE_TRUNC('month', order_date)::date AS month, ROUND(SUM(amount), 2) AS total_spend
        FROM purchases
        GROUP BY month
        ORDER BY month
    """)
    return pd.read_sql(query, conn or engine)


def top_suppliers_by_spend(limit: int = 10, conn=None) -> pd.DataFrame:
    query = text("""
        SELECT s.name, s.category, ROUND(SUM(p.amount), 2) AS total_spend, COUNT(*) AS order_count
        FROM purchases p
        JOIN suppliers s ON s.supplier_id = p.supplier_id
        GROUP BY s.name, s.category
        ORDER BY total_spend DESC
        LIMIT :limit
    """)
    return pd.read_sql(query, conn or engine, params={"limit": limit})


def spend_by_department(conn=None) -> pd.DataFrame:
    query = text("""
        SELECT department, ROUND(SUM(amount), 2) AS total_spend
        FROM purchases
        GROUP BY department
        ORDER BY total_spend DESC
    """)
    return pd.read_sql(query, conn or engine)


def overall_kpis(conn=None) -> dict:
    query = text("""
        SELECT
            ROUND(SUM(amount), 2) AS total_spend,
            COUNT(*) AS total_orders,
            COUNT(DISTINCT supplier_id) AS total_suppliers,
            ROUND(AVG(amount), 2) AS avg_order_value,
            ROUND(100.0 * SUM(CASE WHEN on_time THEN 1 ELSE 0 END) / COUNT(*), 1) AS on_time_pct
        FROM purchases
    """)
    with (conn or engine).connect() as c:
        row = c.execute(query).mappings().first()
    return dict(row)


if __name__ == "__main__":
    print(overall_kpis())
    print(spend_by_category())
