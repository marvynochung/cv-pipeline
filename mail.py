import email
import imaplib
import io
from email.header import decode_header, make_header


def fetch_cvs(address, password, label="CVs"):
    """Return the PDF attachments of every email under the label (read-only)."""
    found = []
    with imaplib.IMAP4_SSL("imap.gmail.com", timeout=30) as box:
        box.login(address, password.replace(" ", ""))
        status, _ = box.select(f'"{label}"', readonly=True)
        if status != "OK":
            raise ValueError(f"No Gmail label called {label}")
        _, data = box.search(None, "ALL")
        for number in data[0].split():
            _, parts = box.fetch(number, "(RFC822)")
            message = email.message_from_bytes(parts[0][1])
            for part in message.walk():
                name = str(make_header(decode_header(part.get_filename() or "")))
                if name.lower().endswith(".pdf"):
                    attachment = io.BytesIO(part.get_payload(decode=True))
                    attachment.name = name
                    found.append(attachment)
    return found
