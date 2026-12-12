# CV Automation Pipeline

Turns a batch of PDF CVs into one reviewable Excel sheet (name, email, phone, skills, experience, education).

## Run
    python -m venv .venv
    source .venv/bin/activate      # Windows: .venv\Scripts\activate
    pip install -r requirements.txt
    streamlit run app.py

## How it works
`pdfplumber` reads the text, regex finds contacts, and section headings split the rest.

## Limitations
- Scanned (image-only) PDFs are flagged, not read.
- Two-column layouts and unusual headings can extract wrongly.
- Name detection is a guess. Review rows before use.
- Accuracy has not been measured on real CVs.

Built with AI assistance.
