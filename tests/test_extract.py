from io import BytesIO
from unittest.mock import patch
import shutil
import pytest
from PIL import Image, ImageDraw, ImageFont
from reportlab.pdfgen.canvas import Canvas
from ocr import read_image, pytesseract
from pdf_reader import read_pdf

def pdf(lines, password=None):
    buf = BytesIO()
    c = Canvas(buf, encrypt=password)
    for line in lines:
        c.drawString(40,750,line)
        c.showPage()
    c.save()
    return buf.getvalue()

def test_multi():
    assert read_pdf(pdf(["Role","Skills"])) == "Role\n\nSkills"

@pytest.mark.parametrize("data",[b"bad", b"%PDF-1.7 broken",pdf([""]),pdf(["secret"],"locked"),pdf(["Hi"]*13)])
def test_invalid(data):
    with pytest.raises(ValueError):
        read_pdf(data)

def picture():
    im = Image.new("RGB",(800,150),"white")
    ImageDraw.Draw(im).text((30,40),"Interview fee required",fill="black",font=ImageFont.load_default(size=48))
    buf = BytesIO()
    im.save(buf,"PNG")
    return buf.getvalue()

def test_missing():
    with patch("ocr.pytesseract.image_to_string",side_effect=pytesseract.TesseractNotFoundError()):
        with pytest.raises(ValueError, match="Tesseract"):
            read_image(picture(),"png")

def test_real_ocr():
    if not shutil.which(pytesseract.pytesseract.tesseract_cmd):
        pytest.skip("Install Tesseract for live OCR")
    assert "fee" in read_image(picture(),"png").lower()
