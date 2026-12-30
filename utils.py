from pathlib import Path
from werkzeug.utils import secure_filename
from config import TEXT_LIMIT
from pdf_reader import read_pdf
from ocr import read_image

def clean(text):
    text = text.replace("\r\n", "\n").strip()
    if not text or not any(c.isalnum() for c in text):
        raise ValueError("Enter a job description containing readable text.")
    if len(text) > TEXT_LIMIT or "\0" in text:
        raise ValueError("Use plain text up to 12,000 characters.")
    return text

def extract_file(file):
    if not file:
        raise ValueError("Choose a PDF, PNG or JPEG first.")
    ext = Path(secure_filename(file.filename)).suffix.lower()[1:]
    if ext not in {"jpg","jpeg","png","pdf"}:
        raise ValueError("Unsupported file. Choose PDF, JPG, JPEG or PNG.")
    data = file.read(5242881)
    if not data or len(data) > 5242880:
        raise ValueError("Use a nonempty file up to 5 MB.")
    if ext == "pdf":
        return clean(read_pdf(data)), "PDF"
    return clean(read_image(data, ext)), "Image"
