"""Data analysis functions for business KPIs."""
import pandas as pd
from .db import query

def revenue_trends() -> pd.DataFrame:
    """Monthly revenue trend over the last 12 months."""
    rows = query("""
        SELECT 
            strftime('%Y-%m', sale_date) AS month,
            SUM(total_amount) AS revenue,
            COUNT(*) AS transactions,
            AVG(total_amount) AS avg_order_value
        FROM sales
        WHERE status = 'Completed'
        GROUP BY month
        ORDER BY month DESC
        LIMIT 12
    """)
    df = pd.DataFrame(rows)
    if not df.empty:
        df['month'] = pd.to_datetime(df['month'] + '-01')
        df['mom_growth'] = df['revenue'].pct_change() * 100
    return df


def revenue_by_region() -> pd.DataFrame:
    """Revenue breakdown by region/country."""
    rows = query("""
        SELECT r.country, r.region_name,
               SUM(s.total_amount) AS revenue,
               COUNT(DISTINCT s.customer_id) AS customer_count,
               COUNT(*) AS orders
        FROM sales s
        JOIN regions r ON s.region_id = r.region_id
        WHERE s.status = 'Completed'
        GROUP BY r.country, r.region_name
        ORDER BY revenue DESC
    """)
    return pd.DataFrame(rows)


def top_products(limit: int = 10) -> pd.DataFrame:
    """Top N products by revenue."""
    rows = query("""
        SELECT p.product_name, p.category,
               SUM(s.quantity) AS units_sold,
               SUM(s.total_amount) AS revenue,
               COUNT(DISTINCT s.customer_id) AS unique_buyers
        FROM sales s
        JOIN products p ON s.product_id = p.product_id
        WHERE s.status = 'Completed'
        GROUP BY p.product_id
        ORDER BY revenue DESC
        LIMIT ?
    """, (limit,))
    return pd.DataFrame(rows)


def product_category_mix() -> pd.DataFrame:
    """Revenue breakdown by product category."""
    rows = query("""
        SELECT p.category,
               SUM(s.total_amount) AS revenue,
               SUM(s.quantity) AS units_sold,
               ROUND(AVG(p.unit_price - p.cost_price), 2) AS avg_margin
        FROM sales s
        JOIN products p ON s.product_id = p.product_id
        WHERE s.status = 'Completed'
        GROUP BY p.category
        ORDER BY revenue DESC
    """)
    return pd.DataFrame(rows)


def customer_segments() -> pd.DataFrame:
    """Customer segmentation analysis."""
    rows = query("""
        SELECT c.segment,
               COUNT(DISTINCT c.customer_id) AS total_customers,
               COUNT(s.sale_id) AS total_orders,
               SUM(s.total_amount) AS total_revenue,
               ROUND(AVG(s.total_amount), 2) AS avg_order_value
        FROM customers c
        LEFT JOIN sales s ON c.customer_id = s.customer_id AND s.status = 'Completed'
        GROUP BY c.segment
        ORDER BY total_revenue DESC
    """)
    return pd.DataFrame(rows)


def monthly_kpis() -> dict:
    """Current month KPIs vs previous month."""
    rows = query("""
        WITH monthly AS (
            SELECT 
                strftime('%Y-%m', sale_date) AS month,
                SUM(total_amount) AS revenue,
                COUNT(*) AS orders,
                COUNT(DISTINCT customer_id) AS active_customers
            FROM sales WHERE status = 'Completed'
            GROUP BY month
            ORDER BY month DESC LIMIT 2
        )
        SELECT * FROM monthly
    """)
    if len(rows) < 2:
        return {"current_revenue": 0, "prev_revenue": 0, "growth": 0}
    curr, prev = rows[0], rows[1]
    growth = ((curr['revenue'] - prev['revenue']) / prev['revenue'] * 100) if prev['revenue'] > 0 else 0
    return {
        "month": curr['month'],
        "revenue": curr['revenue'],
        "orders": curr['orders'],
        "active_customers": curr['active_customers'],
        "prev_revenue": prev['revenue'],
        "revenue_growth_pct": round(growth, 1),
    }


def sales_by_payment_method() -> pd.DataFrame:
    """Sales distribution by payment method."""
    rows = query("""
        SELECT payment_method,
               COUNT(*) AS transactions,
               SUM(total_amount) AS total_amount
        FROM sales WHERE status = 'Completed'
        GROUP BY payment_method
        ORDER BY total_amount DESC
    """)
    return pd.DataFrame(rows)
