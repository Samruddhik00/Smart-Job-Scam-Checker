from io import BytesIO
import pdfplumber
from pdfminer.pdfdocument import PDFPasswordIncorrect

def read_pdf(data):
    if not data.startswith(b"%PDF-"):
        raise ValueError("Invalid PDF header. Export a new PDF.")
    parts = []
    try:
        with pdfplumber.open(BytesIO(data)) as pdf:
            if len(pdf.pages) > 12:
                raise OverflowError
            for page in pdf.pages:
                parts.append(page.extract_text() or "")
                page.close()
    except PDFPasswordIncorrect as exc:
        raise ValueError("Please provide an unlocked PDF without a password.") from exc
    except OverflowError as exc:
        raise ValueError("Limit the PDF to 12 pages.") from exc
    except Exception as exc:
        raise ValueError("Cannot read this PDF. Check for corruption or password protection.") from exc
    if not any(p.strip() for p in parts):
        raise ValueError("No selectable text. Scanned PDFs need OCR. Upload each page as an image.")
    if not all(p.strip() for p in parts):
        raise ValueError("Some pages lack text. Remove blank pages or upload scans as images for OCR.")
    return "\n\n".join(parts).strip()
