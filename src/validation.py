"""Data quality validation functions."""
import pandas as pd
from .db import get_connection


def check_nulls() -> pd.DataFrame:
    """Check for NULL values in key columns."""
    conn = get_connection()
    tables = ['customers', 'products', 'sales', 'regions']
    results = []
    for table in tables:
        cols = [r[1] for r in conn.execute(f"PRAGMA table_info({table})").fetchall()]
        for col in cols:
            count = conn.execute(
                f"SELECT COUNT(*) FROM {table} WHERE {col} IS NULL"
            ).fetchone()[0]
            if count > 0:
                results.append({"table": table, "column": col, "null_count": count})
    conn.close()
    return pd.DataFrame(results)


def check_duplicates() -> pd.DataFrame:
    """Check for duplicate entries."""
    conn = get_connection()
    dupes = conn.execute("""
        SELECT customer_id, product_id, sale_date, COUNT(*) as cnt
        FROM sales
        GROUP BY customer_id, product_id, sale_date
        HAVING cnt > 1
    """).fetchall()
    conn.close()
    return pd.DataFrame(
        [dict(r) for r in dupes],
        columns=["customer_id", "product_id", "sale_date", "duplicate_count"],
    )


def check_outliers(threshold: float = 3.0) -> pd.DataFrame:
    """Detect outliers in sale amounts using Z-score method."""
    conn = get_connection()
    stats = conn.execute("""
        SELECT AVG(total_amount) AS mean_val,
               AVG(total_amount * total_amount) - AVG(total_amount) * AVG(total_amount) AS variance
        FROM sales WHERE status = 'Completed'
    """).fetchone()
    if not stats or stats[1] is None or stats[1] <= 0:
        conn.close()
        return pd.DataFrame()
    mean_val = stats[0]
    std_dev = stats[1] ** 0.5
    rows = conn.execute("""
        SELECT sale_id, sale_date, customer_id, total_amount,
               (total_amount - ?) / ? AS z_score
        FROM sales WHERE status = 'Completed'
        HAVING ABS(z_score) > ?
    """, (mean_val, std_dev, threshold)).fetchall()
    conn.close()
    if not rows:
        return pd.DataFrame()
    return pd.DataFrame(
        [dict(r) for r in rows],
        columns=["sale_id", "sale_date", "customer_id", "total_amount", "z_score"],
    )


def data_completeness() -> dict:
    """Report overall data completeness metrics."""
    conn = get_connection()
    tables = {}
    for table in ['sales', 'customers', 'products', 'regions']:
        total = conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
        tables[table] = total
    conn.close()
    return {
        "total_sales": tables.get("sales", 0),
        "total_customers": tables.get("customers", 0),
        "total_products": tables.get("products", 0),
        "total_regions": tables.get("regions", 0),
    }
