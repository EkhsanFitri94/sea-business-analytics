"""Excel export utilities with formatting."""
import pandas as pd
from io import BytesIO
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils.dataframe import dataframe_to_rows
from openpyxl.chart import BarChart, Reference
import os


TITLE_FONT = Font(name="Calibri", size=14, bold=True, color="1F4E79")
HEADER_FONT = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
HEADER_FILL = PatternFill(start_color="1F4E79", end_color="1F4E79", fill_type="solid")
THIN_BORDER = Border(
    left=Side(style="thin"),
    right=Side(style="thin"),
    top=Side(style="thin"),
    bottom=Side(style="thin"),
)


def _style_header(ws, num_cols: int):
    """Apply header styling to first row."""
    for col in range(1, num_cols + 1):
        cell = ws.cell(row=1, column=col)
        cell.font = HEADER_FONT
        cell.fill = HEADER_FILL
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.border = THIN_BORDER


def _auto_width(ws, num_cols: int, num_rows: int):
    """Auto-fit column widths."""
    for col in range(1, num_cols + 1):
        max_len = 0
        for row in range(1, num_rows + 1):
            val = ws.cell(row=row, column=col).value
            if val:
                max_len = max(max_len, len(str(val)))
        ws.column_dimensions[ws.cell(row=1, column=col).column_letter].width = min(
            max_len + 4, 40
        )


def export_kpi_report(
    revenue_trends: pd.DataFrame,
    region_data: pd.DataFrame,
    top_products: pd.DataFrame,
    completeness: dict,
) -> BytesIO:
    """Generate a formatted multi-sheet Excel KPI report."""
    wb = Workbook()
    wb.remove(wb.active)

    # Sheet 1: Summary
    ws = wb.create_sheet("KPI Summary")
    ws.append(["SEA Business Analytics - KPI Report"])
    ws.merge_cells("A1:D1")
    ws["A1"].font = TITLE_FONT
    ws.append(["Total Sales", completeness.get("total_sales", 0)])
    ws.append(["Total Customers", completeness.get("total_customers", 0)])
    ws.append(["Total Products", completeness.get("total_products", 0)])
    ws.append(["Regions Covered", completeness.get("total_regions", 0)])

    # Sheet 2: Revenue Trends
    ws2 = wb.create_sheet("Revenue Trends")
    if not revenue_trends.empty:
        cols = ["month", "revenue", "transactions", "avg_order_value", "mom_growth"]
        for r in dataframe_to_rows(revenue_trends[cols], index=False, header=True):
            ws2.append(r)
        _style_header(ws2, len(cols))
        _auto_width(ws2, len(cols), ws2.max_row)

    # Sheet 3: Regional Breakdown
    ws3 = wb.create_sheet("Regional Breakdown")
    for r in dataframe_to_rows(region_data, index=False, header=True):
        ws3.append(r)
    _style_header(ws3, len(region_data.columns))
    _auto_width(ws3, len(region_data.columns), ws3.max_row)

    # Sheet 4: Top Products
    ws4 = wb.create_sheet("Top Products")
    for r in dataframe_to_rows(top_products, index=False, header=True):
        ws4.append(r)
    _style_header(ws4, len(top_products.columns))
    _auto_width(ws4, len(top_products.columns), ws4.max_row)

    output = BytesIO()
    wb.save(output)
    output.seek(0)
    return output
