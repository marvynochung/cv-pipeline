"""Extract structured fields from CV PDFs using simple rules."""
import os
import re
import pdfplumber
import pytesseract

WINDOWS_PATH = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
if os.path.exists(WINDOWS_PATH):
    pytesseract.pytesseract.tesseract_cmd = WINDOWS_PATH

HEADINGS = {
    "skills": ["skills", "technical skills", "core skills", "key skills", "core competencies", "what i do", "expertise", "competencies"],
    "experience": ["experience", "work experience", "professional experience", "employment history", "work history", "where i have worked", "career history", "relevant experience"],
    "education": ["education", "academic background", "education and training", "studies", "qualifications", "academic qualifications"],
    "other": ["summary", "profile", "professional summary", "projects", "certifications",
              "contact", "referees", "references", "languages", "interests"],
}
FIELDS = ["file", "name", "email", "phone", "skills", "experience", "education", "status"]


def find_gutter(page, words):
    """Return (x, header_bottom) if the page has two columns, else None."""
    best = None
    for x in range(int(page.width * 0.25), int(page.width * 0.7), 3):
        crossing = [w for w in words if w["x0"] < x + 3 and w["x1"] > x - 3]
        bottom = max((w["bottom"] for w in crossing), default=0)
        if bottom > page.height * 0.3:
            continue
        below = [w for w in words if w["top"] >= bottom]
        left = sum(w["x1"] < x for w in below)
        if left < 15 or len(below) - left < 15:
            continue
        if best is None or bottom < best[1]:
            best = (x, bottom)
    return best


def page_text(page):
    gutter = find_gutter(page, page.extract_words())
    if not gutter:
        return page.extract_text() or ""
    x, y = gutter
    x0, top, x1, bottom = page.bbox
    boxes = [(x0, top, x1, y), (x0, y, x, bottom), (x, y, x1, bottom)]
    return "\n".join(page.crop(b).extract_text() or "" for b in boxes if b[3] > b[1])


def read_pdf(source):
    with pdfplumber.open(source) as pdf:
        return "\n".join(page_text(page) for page in pdf.pages)


def squash(text):
    """Ignore case and spacing, so 'S K I L L S' matches 'skills'."""
    return re.sub(r"\s+", "", text.lower().replace("&", "and")).strip(":")


def read_scan(source):
    with pdfplumber.open(source) as pdf:
        return "\n".join(pytesseract.image_to_string(p.to_image(resolution=300).original)
                         for p in pdf.pages)


def split_sections(lines):
    sections, current = {}, None
    for line in lines:
        key = squash(line)
        match = next((s for s, names in HEADINGS.items() if key in map(squash, names)), None)
        if match:
            current = match
        elif current:
            sections.setdefault(current, []).append(line)
    return sections


def parse_cv(text):
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    email = re.search(r"[\w.+-]+@[\w-]+(\.[\w-]+)+", text)
    phone = re.search(r"(\+\d{1,3}|\b0)[\d ()-]{7,14}\d", text)
    # Guess: the first short line made only of letters is the name
    name = next((l for l in lines[:5]
                 if re.fullmatch(r"[^\W\d_]+([ .'’-]+[^\W\d_]+){1,4}\.?", l)
                 and l.lower() not in ("curriculum vitae",)), "")
    sections = split_sections(lines)
    row = {"name": name.title(),
           "email": email.group() if email else "",
           "phone": phone.group() if phone else ""}
    for field in ("skills", "experience", "education"):
        row[field] = "\n".join(sections.get(field, []))
    return row


def biggest_name(source):
    """The name is usually the largest text on page one, wherever it sits."""
    with pdfplumber.open(source) as pdf:
        lines = pdf.pages[0].extract_text_lines()
    skip = {squash(n) for names in HEADINGS.values() for n in names} | {"curriculumvitae", "resume"}
    for line in sorted(lines, key=lambda l: -max(c["size"] for c in l["chars"])):
        # Split at wide gaps so text from a neighbouring column is not joined on
        parts, last = [""], None
        for c in line["chars"]:
            if last is not None and c["x0"] - last > c["size"] * 1.5:
                parts.append("")
            elif last is not None and c["x0"] - last > c["size"] * 0.2:
                parts[-1] += " "
            parts[-1] += c["text"]
            last = c["x1"]
        size = max(c["size"] for c in line["chars"])
        if size < 14:
            break
        for part in map(str.strip, parts):
            words = part.split()
            if 2 <= len(words) <= 5 and squash(part) not in skip and all(
                    w.replace("'", "").replace("-", "").replace(".", "").isalpha() for w in words):
                return part.title()
    return ""


def process(source, filename):
    row = dict.fromkeys(FIELDS, "")
    row["file"] = filename
    try:
        text = read_pdf(source)
        scanned = not text.strip()
        if scanned:
            text = read_scan(source)
        if not text.strip():
            row["status"] = "No text found, even with OCR"
            return row
        row.update(parse_cv(text))
        row["name"] = biggest_name(source) or row["name"]
        missing = [f for f in FIELDS[1:-1] if not row[f]]
        row["status"] = "Check: missing " + ", ".join(missing) if missing else "OK"
        if scanned:
            row["status"] = "Check: read by OCR"
    except Exception as error:
        row["status"] = f"Failed: {type(error).__name__}"
    return row
