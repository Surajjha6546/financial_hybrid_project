import os
import sqlite3
import pandas as pd
from datetime import datetime

# PDF
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors

# Excel
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment


DB_PATH = "finance.db"


# ---------------------------------------------------------
# Helper function — fetch table from DB as DataFrame
# ---------------------------------------------------------
def fetch_table(table_name: str) -> pd.DataFrame:
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql(f"SELECT * FROM {table_name}", conn)
    conn.close()
    return df


# ---------------------------------------------------------
# 1️⃣ Generate PDF Report
# ---------------------------------------------------------
def generate_pdf_report():
    # Make sure reports directory exists
    os.makedirs("reports", exist_ok=True)

    file_path = f"reports/financial_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"

    # PDF setup
    doc = SimpleDocTemplate(file_path, pagesize=letter)
    elements = []
    styles = getSampleStyleSheet()

    # Title
    title = Paragraph("Financial Insights Report", styles["Title"])
    elements.append(title)
    elements.append(Spacer(1, 20))

    # ---- Add USA CPI ----
    elements.append(Paragraph("USA CPI (Offline Source)", styles["Heading2"]))
    df_usa = fetch_table("usa_cpi")
    elements.append(make_pdf_table(df_usa))
    elements.append(Spacer(1, 20))

    # ---- Add India CPI ----
    elements.append(Paragraph("India CPI Breakdown", styles["Heading2"]))
    df_india = fetch_table("india_cpi")
    elements.append(make_pdf_table(df_india))
    elements.append(Spacer(1, 20))

    # ---- Add Global Inflation ----
    elements.append(Paragraph("Global Inflation Summary", styles["Heading2"]))
    df_global = fetch_table("global_inflation")
    elements.append(make_pdf_table(df_global))
    elements.append(Spacer(1, 20))

    # ---- Add Liquidity ----
    elements.append(Paragraph("Liquidity Data", styles["Heading2"]))
    df_liq = fetch_table("liquidity")
    elements.append(make_pdf_table(df_liq))
    elements.append(Spacer(1, 20))

    # FINAL BUILD
    doc.build(elements)
    return file_path


# ---------------------------------------------------------
# Helper: Convert DataFrame to ReportLab Table
# ---------------------------------------------------------
def make_pdf_table(df: pd.DataFrame):
    data = [df.columns.tolist()] + df.values.tolist()

    table = Table(data, repeatRows=1)
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.darkblue),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("GRID", (0, 0), (-1, -1), 0.25, colors.grey),
                ("FONTSIZE", (0, 0), (-1, -1), 8),
            ]
        )
    )
    return table


# ---------------------------------------------------------
# 2️⃣ Generate Excel Report
# ---------------------------------------------------------
def generate_excel_report():
    os.makedirs("reports", exist_ok=True)

    file_path = f"reports/financial_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"

    wb = Workbook()
    wb.remove(wb.active)  # Remove default sheet

    tables = {
        "USA_CPI": fetch_table("usa_cpi"),
        "India_CPI": fetch_table("india_cpi"),
        "Global_Inflation": fetch_table("global_inflation"),
        "Liquidity": fetch_table("liquidity"),
    }

    for sheet_name, df in tables.items():
        ws = wb.create_sheet(sheet_name)

        # Header
        for col_num, column_title in enumerate(df.columns, start=1):
            cell = ws.cell(row=1, column=col_num, value=column_title)
            cell.font = Font(bold=True)
            cell.alignment = Alignment(horizontal="center")

        # Data rows
        for row_idx, row_data in df.iterrows():
            for col_idx, value in enumerate(row_data, start=1):
                ws.cell(row=row_idx + 2, column=col_idx, value=value)

        # Auto column widths
        for col_cells in ws.columns:
            max_length = max(len(str(cell.value)) for cell in col_cells)
            ws.column_dimensions[col_cells[0].column_letter].width = max_length + 2

    wb.save(file_path)
    return file_path
