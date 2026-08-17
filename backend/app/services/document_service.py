import uuid

from app.services import ocr_service


def new_document_id() -> str:
    return f"doc_{uuid.uuid4().hex[:10]}"


def detect_type(filename: str, content_type: str | None) -> str:
    lower = filename.lower()
    if lower.endswith(".pdf") or content_type == "application/pdf":
        return "pdf"
    if lower.endswith((".png", ".jpg", ".jpeg", ".webp", ".bmp")) or (content_type or "").startswith("image/"):
        return "image"
    return "text"


def extract_pages(filename: str, content_type: str | None, file_bytes: bytes) -> list[dict]:
    doc_type = detect_type(filename, content_type)
    if doc_type == "pdf":
        return ocr_service.extract_from_pdf(file_bytes)
    if doc_type == "image":
        return ocr_service.extract_from_image(file_bytes)
    return ocr_service.extract_from_text(file_bytes)
