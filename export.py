import io
import pandas as pd
from openpyxl.styles import Alignment, Font, PatternFill

WIDTHS = {"match": 10, "name": 24, "email": 30, "phone": 18, "skills": 45,
          "experience": 70, "education": 35, "file": 24, "status": 22}


def to_excel(table):
    table = table[[c for c in WIDTHS if c in table.columns]]
    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        table.to_excel(writer, index=False, sheet_name="Candidates")
        sheet = writer.sheets["Candidates"]
        for column in sheet.columns:
            sheet.column_dimensions[column[0].column_letter].width = WIDTHS[column[0].value]
        for number, row in enumerate(sheet.iter_rows(), 1):
            sheet.row_dimensions[number].height = 22 if number == 1 else 90
            for cell in row:
                cell.alignment = Alignment(wrap_text=True, vertical="top")
                if cell.data_type == "f":  # never run CV text as a formula
                    cell.data_type = "s"
                if number == 1:
                    cell.font = Font(bold=True, color="FFFFFF")
                    cell.fill = PatternFill("solid", fgColor="0F766E")
        sheet.freeze_panes = "C2"
        sheet.auto_filter.ref = sheet.dimensions
    return buffer.getvalue()
