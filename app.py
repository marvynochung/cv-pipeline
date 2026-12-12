import io
import zipfile
from datetime import datetime
from pathlib import Path
import pandas as pd
import streamlit as st
from export import to_excel
from extractor import FIELDS, process
from mail import fetch_cvs
from sheets import send

st.set_page_config(page_title="CV Pipeline", page_icon="📄", layout="wide")
st.title("CV Automation Pipeline")
files = st.file_uploader("Upload CVs (PDF)", type="pdf", accept_multiple_files=True)

if st.button("Fetch from Gmail"):
    try:
        st.session_state.mail = fetch_cvs(st.secrets["gmail_address"], st.secrets["gmail_app_password"])
        st.success(f"Found {len(st.session_state.mail)} PDF(s) under the CVs label.")
    except Exception as error:
        st.error(f"{type(error).__name__}: {error}")
files = list(files or []) + st.session_state.get("mail", [])

if files:
    table = pd.DataFrame([process(f, f.name) for f in files], columns=FIELDS)

    flagged = table[table["status"] != "OK"]
    if len(flagged):
        st.subheader("Needs review")
        st.caption("Double-click a cell to fill it in. Changes go into the Excel file.")
        fixed = st.data_editor(flagged, hide_index=True, disabled=["file", "status"])
        table.update(fixed)
        problems = io.BytesIO()
        with zipfile.ZipFile(problems, "w") as bundle:
            for number, f in enumerate(files):
                if number in flagged.index:
                    bundle.writestr(f"{number + 1}_{f.name}", f.getvalue())
        st.download_button("Download flagged PDFs", problems.getvalue(), "needs_review.zip")

    left, right = st.columns(2)
    left.metric("CVs processed", len(table))
    right.metric("Need checking", int((table["status"] != "OK").sum()))

    short = [c for c in ["name", "email", "phone", "skills", "status"] if c in table]
    st.dataframe(table[short], hide_index=True)

    pick = st.selectbox("View a candidate", table.index,
                        format_func=lambda i: table.at[i, "name"] or table.at[i, "file"])
    for field in ["skills", "experience", "education"]:
        with st.expander(field.title(), expanded=True):
            st.text(table.at[pick, field] or "Not found")

    link = st.text_input("Google Sheet link")
    if st.button("Send to Google Sheets", disabled=not link):
        try:
            added, skipped = send(table, link)
            st.success(f"Added {added}, skipped {skipped} already in the sheet.")
        except Exception as error:
            st.error(f"{type(error).__name__}: {error}")

    data = to_excel(table)
    st.download_button("Download Excel", data, "candidates.xlsx")
    folder = st.text_input("Or save straight to a folder", placeholder=r"G:\My Drive\Candidates")
    if st.button("Save to folder"):
        if folder and Path(folder).is_dir():
            path = Path(folder) / f"candidates_{datetime.now():%Y-%m-%d_%H%M%S}.xlsx"
            path.write_bytes(data)
            st.success(f"Saved to {path}")
        else:
            st.error("That folder doesn't exist.")
