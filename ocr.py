from io import BytesIO
import os
from PIL import Image, ImageOps
import pytesseract

if os.getenv("TESSERACT_CMD"):
    pytesseract.pytesseract.tesseract_cmd = os.environ["TESSERACT_CMD"]


def read_image(data, extension):
    try:
        with Image.open(BytesIO(data)) as image:
            if image.format != ("PNG" if extension == "png" else "JPEG") or image.width * image.height > 12000000:
                raise ValueError
            image.verify()
        with Image.open(BytesIO(data)) as image:
            gray = ImageOps.autocontrast(ImageOps.exif_transpose(image).convert("L"))
    except Exception as exc:
        raise ValueError("Use a valid PNG or JPEG under 12 megapixels with the correct extension.") from exc
    try:
        text = pytesseract.image_to_string(gray, lang="eng", timeout=15).strip()
    except (pytesseract.TesseractNotFoundError, OSError) as exc:
        raise ValueError("Tesseract is unavailable. Install it and set TESSERACT_CMD or paste text.") from exc
    except RuntimeError as exc:
        raise ValueError("OCR failed or timed out. Try a smaller, sharper image with English text.") from exc
    if not text:
        raise ValueError("No readable words found. Try a clearer screenshot.")
    return text
