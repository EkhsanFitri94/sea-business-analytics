# 📊 SEA Business Analytics Dashboard

[![Python](https://img.shields.io/badge/Python-3.11-blue)](https://python.org)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.28+-red)](https://streamlit.io)
[![SQLite](https://img.shields.io/badge/SQLite-3-green)](https://sqlite.org)
[![License](https://img.shields.io/badge/License-MIT-yellow)](LICENSE)

A full-stack business analytics dashboard built with Python, SQL, and Streamlit. Demonstrates end-to-end data analysis skills for business intelligence roles — from database design and SQL querying to interactive dashboards and formatted Excel reporting.

## 🎯 Features

- **📈 KPI Overview** — Revenue cards, MoM growth, payment method distribution, regional breakdown
- **💰 Sales Analytics** — Top products, category treemap, regional performance, time-series trends
- **👥 Customer Insights** — Segment analysis, RFM-style metrics, top customer ranking
- **✅ Data Quality & Validation** — NULL detection, duplicate checks, Z-score outlier detection
- **📥 Excel Export** — Download formatted multi-sheet KPI report with openpyxl styling

## 🛠 Tech Stack

| Tool | Usage |
|------|-------|
| **Python** | Core data processing, analysis, and app logic |
| **SQL / SQLite** | Relational database with normalized schema, complex JOINs, aggregations |
| **Streamlit** | Interactive dashboard with caching and session state |
| **Plotly** | Interactive charts — line, bar, pie, treemap |
| **pandas** | Data manipulation and transformation |
| **openpyxl** | Formatted Excel report generation with styling |

## 📁 Project Structure

```
sea-business-analytics/
├── app.py                  # Streamlit dashboard (5 pages)
├── requirements.txt        # Python dependencies
├── README.md
├── database/
│   ├── schema.sql          # Database schema (DDL)
│   └── seed.py             # Seed 300+ records of synthetic SEA data
├── src/
│   ├── __init__.py
│   ├── db.py               # SQLite connection helper + parameterized queries
│   ├── analysis.py          # Business analysis functions (KPIs, trends, segments)
│   ├── validation.py        # Data quality checks (NULLs, dupes, outliers)
│   └── export.py            # Excel report generation with openpyxl
└── data/
    └── business.db          # SQLite database (auto-generated)
```

## 🚀 Quick Start

```bash
# 1. Clone
git clone https://github.com/EkhsanFitri94/sea-business-analytics.git
cd sea-business-analytics

# 2. Install dependencies
pip install -r requirements.txt

# 3. Seed the database (300+ records)
python database/seed.py

# 4. Launch dashboard
streamlit run app.py
```

Open http://localhost:8501 in your browser.

## 📊 Data Model

- **8 Regions** across 5 SEA countries (Malaysia, Singapore, Indonesia, Thailand, Vietnam)
- **25 Products** in 5 categories (Cloud, Software, Hardware, Consulting, Support)
- **60 Customers** across 4 segments (Enterprise, SME, Startup, Government)
- **300+ Sales transactions** with realistic patterns

## 🎓 Skills Demonstrated

This project directly maps to Junior Data Analyst job requirements:

| Job Requirement | Demonstrated In |
|----------------|-----------------|
| **SQL** | Complex JOINs, aggregations, parameterized queries, subqueries, window functions (`database/schema.sql`, `src/analysis.py`) |
| **Excel** | Formatted multi-sheet KPI reports with styling, auto-width, headers (`src/export.py`) |
| **Data Visualization** | Interactive Plotly charts — area, bar, pie, treemap, grouped bar (`app.py` pages 1-3) |
| **Python for Data Analysis** | pandas transformations, KPI calculations, MoM growth, segmentation (`src/analysis.py`) |
| **Data Quality & Validation** | NULL detection, duplicate checks, Z-score outlier analysis (`src/validation.py`) |
| **Business KPI Reporting** | Revenue trends, regional breakdown, segment analysis, payment methods (`app.py` pages 1-2) |
| **Cross-team Communication** | Clean dashboard UI, downloadable formatted reports, clear data storytelling (`app.py` all pages) |
| **Process Documentation** | Professional README, inline docstrings, schema documentation (`database/schema.sql`, all `.py` files) |

## 📝 License

MIT — Ekhsan Fitri, 2026
