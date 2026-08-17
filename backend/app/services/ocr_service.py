import io

import fitz  # PyMuPDF
import pytesseract
from PIL import Image


def extract_from_pdf(file_bytes: bytes) -> list[dict]:
    """Returns list of {page, text} using digital text extraction, falling back to OCR per-page if empty."""
    pages: list[dict] = []
    doc = fitz.open(stream=file_bytes, filetype="pdf")
    for i, page in enumerate(doc, start=1):
        text = page.get_text("text").strip()
        if not text:
            pix = page.get_pixmap(dpi=200)
            img = Image.open(io.BytesIO(pix.tobytes("png")))
            text = pytesseract.image_to_string(img).strip()
        if text:
            pages.append({"page": i, "text": text})
    doc.close()
    return pages


def extract_from_image(file_bytes: bytes) -> list[dict]:
    img = Image.open(io.BytesIO(file_bytes))
    text = pytesseract.image_to_string(img).strip()
    return [{"page": 1, "text": text}] if text else []


def extract_from_text(file_bytes: bytes) -> list[dict]:
    text = file_bytes.decode("utf-8", errors="ignore").strip()
    return [{"page": 1, "text": text}] if text else []
