from pathlib import Path
import gspread

KEY = Path(__file__).with_name("credentials.json")
COLUMNS = ["name", "email", "phone", "skills", "experience", "education", "file", "status"]


def send(table, link):
    sheet = gspread.service_account(filename=KEY).open_by_url(link).sheet1
    existing = sheet.get_all_values()
    if not existing:
        sheet.append_row(COLUMNS)
        sheet.freeze(rows=1)
        sheet.format("A1:H1", {"textFormat": {"bold": True}})
        sheet.format("A:H", {"wrapStrategy": "CLIP", "verticalAlignment": "TOP"})
    seen = {row[1].lower() for row in existing[1:] if len(row) > 1 and row[1]}
    rows = []
    for record in table[COLUMNS].fillna("").astype(str).to_dict("records"):
        email = record["email"].lower()
        if email and email in seen:
            continue
        seen.add(email)
        rows.append([record[c][:49000] for c in COLUMNS])
    if rows:
        sheet.append_rows(rows, value_input_option="RAW")
    return len(rows), len(table) - len(rows)
