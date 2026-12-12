# CV Automation Pipeline

Turns a batch of PDF CVs into one reviewable table, then into Excel or a Google Sheet. It reads each CV, pulls out the name, email, phone, skills, experience and education, flags anything it could not find, and lets a person fix the gaps before the data is exported.

It extracts and organises. It does not score or judge candidates.

## Features

- **Upload PDFs** or **fetch them from Gmail** (read-only, from one label).
- **Two-column and sidebar layouts**, plus headings with spaced letters such as `S K I L L S`.
- **OCR for scanned CVs** using Tesseract, which runs locally.
- **Review screen:** CVs with missing fields are listed with editable cells and a zip of the flagged PDFs.
- **Export** to a formatted Excel file, a folder (for example a synced Drive folder) or a Google Sheet. The Sheets export skips emails already in the sheet.

## How it works

PDF → text (or OCR if scanned) → find fields → table → human review → Excel or Google Sheets

| File | Job |
|---|---|
| `app.py` | The Streamlit web page |
| `extractor.py` | Reads PDFs and finds the fields |
| `export.py` | Formats the Excel file |
| `sheets.py` | Writes to Google Sheets |
| `mail.py` | Fetches PDF attachments from Gmail |
| `run.bat` | Double-click launcher for Windows |

## Requirements

- Windows, Python 3.12 or newer (tick **Add Python to PATH** when installing)
- [Tesseract OCR](https://github.com/UB-Mannheim/tesseract/wiki), installed in the default location
- For Google Sheets: a Google Cloud service account (see below)
- For Gmail: an app password (see below)

## Install

```
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
```

## Run

Double-click `run.bat`, or:

```
.venv\Scripts\python -m streamlit run app.py
```

The app opens in your browser at `http://localhost:8501` and only accepts connections from your own computer.

## Set up Google Sheets

1. In Google Cloud Console, create a project and enable the **Google Sheets API**.
2. Create a **service account** (no roles needed), then create a **JSON key** for it.
3. Rename the key `credentials.json` and put it in the project folder.
4. Create a Google Sheet and share it with the service account's email as **Editor**.
5. In the app, paste the sheet's link and click **Send to Google Sheets**.

## Set up Gmail intake

1. Create a Gmail label named exactly `CVs`.
2. Optionally add a Gmail filter that applies it automatically, for example `(CV OR resume OR application OR "curriculum vitae") filename:pdf`.
3. Turn on 2-Step Verification, then create an app password at myaccount.google.com/apppasswords.
4. Create `.streamlit/secrets.toml`:
   ```toml
   gmail_address = "you@gmail.com"
   gmail_app_password = "xxxx xxxx xxxx xxxx"
   ```
5. In the app, click **Fetch from Gmail**.

Only PDFs under the `CVs` label are read, and nothing is changed or deleted in the mailbox. Non-PDF attachments are skipped without a warning.

## Security and privacy

- `credentials.json` and `.streamlit/secrets.toml` are secrets. They are listed in `.gitignore`. Never commit, share or screenshot them.
- An app password gives access to the **whole mailbox**, so revoke it if it leaks.
- CVs are personal data. Keep PDFs and exports out of the repository, and handle them in line with the data protection law that applies to you.
- Gmail and Google Sheets store data on Google's servers, which may be outside your country.

## Customise

- **Colours and font:** `.streamlit/config.toml`
- **Heading words** (for example "Where I Have Worked"): the `HEADINGS` list in `extractor.py`

## Known limitations

- Rule-based extraction. Unusual layouts, three columns, tables and heavily designed CVs can fail.
- OCR output on scans is often incomplete. Review every scanned CV.
- A status of `OK` only means no field was empty. It does not mean the values are correct, so spot-check rows.
- Name detection assumes the name is the largest text on page one.
- Accuracy has been tested on synthetic CVs only. Measure it on your own real CVs before relying on it.

## Status

Built with AI assistance. Private project; all rights reserved.

