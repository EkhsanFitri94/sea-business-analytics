"""SEA Business Analytics Dashboard — Streamlit App."""
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import sys, os

sys.path.insert(0, os.path.dirname(__file__))
from src.db import init_db, query
from src.analysis import (
    revenue_trends,
    revenue_by_region,
    top_products,
    product_category_mix,
    customer_segments,
    monthly_kpis,
    sales_by_payment_method,
)
from src.validation import check_nulls, check_duplicates, check_outliers, data_completeness
from src.export import export_kpi_report

# ── Page Config ──────────────────────────────────────────
st.set_page_config(
    page_title="SEA Business Analytics",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ───────────────────────────────────────────
st.markdown("""
<style>
    .main { background-color: #0d1117; }
    .kpi-card {
        background: #161b22; border: 1px solid #30363d;
        border-radius: 12px; padding: 20px; text-align: center;
        margin: 4px 0;
    }
    .kpi-value { font-size: 2.2rem; font-weight: 700; color: #58a6ff; }
    .kpi-label { font-size: 0.85rem; color: #8b949e; margin-top: 4px; }
    .kpi-delta-positive { color: #3fb950; font-size: 0.9rem; }
    .kpi-delta-negative { color: #f85149; font-size: 0.9rem; }
    .section-title { color: #c9d1d9; font-size: 1.3rem; font-weight: 600; margin: 24px 0 12px 0; }
</style>
""", unsafe_allow_html=True)

# ── Init DB ──────────────────────────────────────────────
@st.cache_resource
def setup_db():
    init_db()

setup_db()

# ── Sidebar ──────────────────────────────────────────────
with st.sidebar:
    st.image("https://img.icons8.com/fluency/96/analytics.png", width=48)
    st.title("SEA Analytics")
    st.caption("Business Intelligence Dashboard")
    st.divider()
    page = st.radio(
        "Navigation",
        ["📈 KPI Overview", "💰 Sales Analytics", "👥 Customer Insights", "✅ Data Quality", "📥 Export Report"],
        label_visibility="collapsed",
    )
    st.divider()
    st.caption(f"Last updated: {datetime.now().strftime('%d %b %Y, %H:%M')}")
    st.caption(f"DB: 300+ transactions • 60 customers • 25 products • 8 regions")

# ── Helper: KPI Card ─────────────────────────────────────
def kpi_card(label, value, delta=None, prefix="RM"):
    delta_html = ""
    if delta is not None:
        cls = "kpi-delta-positive" if delta >= 0 else "kpi-delta-negative"
        sign = "+" if delta >= 0 else ""
        delta_html = f'<div class="{cls}">{sign}{delta:.1f}% vs prev</div>'
    val_str = f"{prefix}{value:,.0f}" if isinstance(value, (int, float)) else str(value)
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-value">{val_str}</div>
        <div class="kpi-label">{label}</div>
        {delta_html}
    </div>""", unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════
# PAGE 1: KPI OVERVIEW
# ═══════════════════════════════════════════════════════════
if page == "📈 KPI Overview":
    st.markdown("## 📈 Key Performance Indicators")

    kpis = monthly_kpis()

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        kpi_card("Monthly Revenue", kpis['revenue'], kpis.get('revenue_growth_pct'))
    with col2:
        kpi_card("Total Orders", kpis['orders'])
    with col3:
        kpi_card("Active Customers", kpis['active_customers'])
    with col4:
        kpi_card("Avg Order Value", kpis['revenue'] / kpis['orders'] if kpis['orders'] else 0)

    st.divider()
    st.markdown('<div class="section-title">📅 12-Month Revenue Trend</div>', unsafe_allow_html=True)
    df_trend = revenue_trends()
    if not df_trend.empty:
        fig = px.area(
            df_trend, x="month", y="revenue",
            title="", labels={"revenue": "Revenue (MYR)", "month": ""},
            color_discrete_sequence=["#58a6ff"],
        )
        fig.update_layout(
            template="plotly_dark", height=380, margin=dict(t=0),
            paper_bgcolor="#0d1117", plot_bgcolor="#0d1117",
        )
        fig.add_scatter(x=df_trend["month"], y=df_trend["revenue"], mode="markers+text",
                        text=[f"{v:,.0f}" for v in df_trend["revenue"]],
                        textposition="top center", marker=dict(size=8, color="#58a6ff"),
                        showlegend=False)
        st.plotly_chart(fig, use_container_width=True)

    col_a, col_b = st.columns(2)
    with col_a:
        st.markdown('<div class="section-title">🌏 Revenue by Country</div>', unsafe_allow_html=True)
        df_region = revenue_by_region()
        fig2 = px.bar(df_region, x="country", y="revenue", color="country",
                      color_discrete_sequence=px.colors.qualitative.Set2,
                      labels={"revenue": "Revenue (MYR)"})
        fig2.update_layout(template="plotly_dark", height=350, showlegend=False,
                           paper_bgcolor="#0d1117", plot_bgcolor="#0d1117", margin=dict(t=0))
        st.plotly_chart(fig2, use_container_width=True)
    with col_b:
        st.markdown('<div class="section-title">💳 Payment Methods</div>', unsafe_allow_html=True)
        df_pm = sales_by_payment_method()
        fig3 = px.pie(df_pm, values="total_amount", names="payment_method",
                      color_discrete_sequence=px.colors.qualitative.Set2, hole=0.5)
        fig3.update_layout(template="plotly_dark", height=350,
                           paper_bgcolor="#0d1117", margin=dict(t=0))
        st.plotly_chart(fig3, use_container_width=True)

# ═══════════════════════════════════════════════════════════
# PAGE 2: SALES ANALYTICS
# ═══════════════════════════════════════════════════════════
elif page == "💰 Sales Analytics":
    st.markdown("## 💰 Sales Analytics")
    with st.expander("🔍 Filter", expanded=False):
        c1, c2 = st.columns(2)
        with c1:
            cat_filter = st.multiselect("Category", ["Cloud Services","Software","Hardware","Consulting","Support"], default=[])
        with c2:
            region_filter = st.multiselect("Country", ["Malaysia","Singapore","Indonesia","Thailand","Vietnam"], default=[])

    st.markdown('<div class="section-title">🏆 Top 10 Products</div>', unsafe_allow_html=True)
    df_top = top_products(10)
    fig4 = px.bar(df_top, y="product_name", x="revenue", color="category", orientation="h",
                  color_discrete_sequence=px.colors.qualitative.Set2,
                  labels={"revenue": "Revenue (MYR)", "product_name": ""})
    fig4.update_layout(template="plotly_dark", height=420,
                       paper_bgcolor="#0d1117", plot_bgcolor="#0d1117", margin=dict(t=0))
    st.plotly_chart(fig4, use_container_width=True)

    col_c, col_d = st.columns(2)
    with col_c:
        st.markdown('<div class="section-title">📦 Category Revenue Mix</div>', unsafe_allow_html=True)
        df_cat = product_category_mix()
        fig5 = px.treemap(df_cat, path=["category"], values="revenue",
                          color="revenue", color_continuous_scale="Blues")
        fig5.update_layout(template="plotly_dark", height=350,
                           paper_bgcolor="#0d1117", margin=dict(t=0))
        st.plotly_chart(fig5, use_container_width=True)
    with col_d:
        st.markdown('<div class="section-title">📊 Regional Breakdown</div>', unsafe_allow_html=True)
        df_reg = revenue_by_region()
        fig6 = px.bar(df_reg, x="region_name", y="orders", color="country",
                      color_discrete_sequence=px.colors.qualitative.Set2,
                      labels={"orders": "Orders", "region_name": ""})
        fig6.update_layout(template="plotly_dark", height=350, showlegend=False,
                           paper_bgcolor="#0d1117", plot_bgcolor="#0d1117", margin=dict(t=0))
        st.plotly_chart(fig6, use_container_width=True)

# ═══════════════════════════════════════════════════════════
# PAGE 3: CUSTOMER INSIGHTS
# ═══════════════════════════════════════════════════════════
elif page == "👥 Customer Insights":
    st.markdown("## 👥 Customer Insights")
    st.markdown('<div class="section-title">🎯 Segment Analysis</div>', unsafe_allow_html=True)
    df_seg = customer_segments()
    col_e, col_f = st.columns(2)
    with col_e:
        fig7 = px.pie(df_seg, values="total_revenue", names="segment",
                      color_discrete_sequence=px.colors.qualitative.Set2, hole=0.5)
        fig7.update_layout(template="plotly_dark", height=380,
                           paper_bgcolor="#0d1117", margin=dict(t=0))
        st.plotly_chart(fig7, use_container_width=True)
    with col_f:
        fig8 = go.Figure()
        for _, row in df_seg.iterrows():
            fig8.add_trace(go.Bar(
                name=row['segment'],
                x=["Revenue", "Orders", "AOV"],
                y=[row['total_revenue'], row['total_orders'], row['avg_order_value']],
                text=[f"RM{row['total_revenue']:,.0f}", f"{row['total_orders']}", f"RM{row['avg_order_value']:,.0f}"],
                textposition="auto",
            ))
        fig8.update_layout(template="plotly_dark", height=380, barmode="group",
                           paper_bgcolor="#0d1117", plot_bgcolor="#0d1117", margin=dict(t=0))
        st.plotly_chart(fig8, use_container_width=True)

    st.markdown('<div class="section-title">👤 Top Customers by Revenue</div>', unsafe_allow_html=True)
    df_cust = query("""
        SELECT c.customer_name, c.segment, c.country,
               SUM(s.total_amount) AS total_spent,
               COUNT(s.sale_id) AS orders,
               ROUND(AVG(s.total_amount), 2) AS avg_order
        FROM sales s
        JOIN customers c ON s.customer_id = c.customer_id
        WHERE s.status = 'Completed'
        GROUP BY c.customer_id
        ORDER BY total_spent DESC
        LIMIT 15
    """)
    df_cust = pd.DataFrame(df_cust)
    st.dataframe(df_cust, use_container_width=True, hide_index=True,
                 column_config={
                     "total_spent": st.column_config.NumberColumn(format="RM %.2f"),
                     "avg_order": st.column_config.NumberColumn(format="RM %.2f"),
                 })

# ═══════════════════════════════════════════════════════════
# PAGE 4: DATA QUALITY
# ═══════════════════════════════════════════════════════════
elif page == "✅ Data Quality":
    st.markdown("## ✅ Data Quality & Validation")

    completeness = data_completeness()
    c1, c2, c3, c4 = st.columns(4)
    with c1: st.metric("Total Sales", completeness['total_sales'])
    with c2: st.metric("Customers", completeness['total_customers'])
    with c3: st.metric("Products", completeness['total_products'])
    with c4: st.metric("Regions", completeness['total_regions'])

    st.divider()

    st.markdown('<div class="section-title">🔍 NULL Value Check</div>', unsafe_allow_html=True)
    df_nulls = check_nulls()
    if df_nulls.empty:
        st.success("✅ No NULL values detected in any table.")
    else:
        st.warning("⚠️ NULL values found:")
        st.dataframe(df_nulls, use_container_width=True)

    st.markdown('<div class="section-title">🔁 Duplicate Check</div>', unsafe_allow_html=True)
    df_dupes = check_duplicates()
    if df_dupes.empty:
        st.success("✅ No duplicate sales records found.")
    else:
        st.warning(f"⚠️ {len(df_dupes)} duplicate records found:")
        st.dataframe(df_dupes, use_container_width=True)

    st.markdown('<div class="section-title">📊 Outlier Detection (Z-Score > 3.0)</div>', unsafe_allow_html=True)
    df_out = check_outliers()
    if df_out.empty:
        st.success("✅ No significant outliers detected.")
    else:
        st.warning(f"⚠️ {len(df_out)} potential outliers:")
        st.dataframe(df_out, use_container_width=True)

# ═══════════════════════════════════════════════════════════
# PAGE 5: EXPORT
# ═══════════════════════════════════════════════════════════
elif page == "📥 Export Report":
    st.markdown("## 📥 Export KPI Report to Excel")
    st.info("Generate a formatted Excel report with KPI summary, revenue trends, regional breakdown, and top products.")

    if st.button("🚀 Generate Excel Report", type="primary"):
        with st.spinner("Generating report..."):
            df_trend = revenue_trends()
            df_region = revenue_by_region()
            df_top = top_products()
            completeness = data_completeness()

            excel_bytes = export_kpi_report(df_trend, df_region, df_top, completeness)

        st.success("✅ Report generated!")
        st.download_button(
            label="📥 Download SEA_Business_KPI_Report.xlsx",
            data=excel_bytes,
            file_name=f"SEA_Business_KPI_Report_{datetime.now().strftime('%Y%m%d')}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
