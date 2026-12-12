"""OCR and text extraction for receipt images and PDFs.

Images require the Tesseract OCR executable plus pytesseract/Pillow.
PDFs are first read as embedded text with pdfplumber; scanned pages are
rendered and OCR'd when pdf2image and Poppler are installed.
"""
from __future__ import annotations

from pathlib import Path
from typing import Any


SUPPORTED_IMAGES = {".png", ".jpg", ".jpeg", ".tif", ".tiff", ".bmp", ".webp"}


class DocumentReadError(RuntimeError):
    """Raised when a document cannot be read or OCR dependencies are missing."""


def extract_text(file_path: str | Path, language: str = "eng") -> dict[str, Any]:
    path = Path(file_path)
    if not path.exists() or not path.is_file():
        raise DocumentReadError(f"File does not exist: {path}")

    suffix = path.suffix.lower()
    if suffix in SUPPORTED_IMAGES:
        return _ocr_image(path, language)
    if suffix == ".pdf":
        return _read_pdf(path, language)
    raise DocumentReadError(
        f"Unsupported file type '{suffix}'. Upload a PDF, PNG, JPG, JPEG, TIFF, BMP or WEBP file."
    )


def _ocr_image(path: Path, language: str) -> dict[str, Any]:
    try:
        from PIL import Image
        import pytesseract
    except ImportError as exc:
        raise DocumentReadError(
            "Image OCR dependencies are missing. Install requirements.txt (Pillow and pytesseract)."
        ) from exc

    try:
        with Image.open(path) as image:
            text = pytesseract.image_to_string(image, lang=language)
    except Exception as exc:
        raise DocumentReadError(
            "Could not OCR this image. Check that Tesseract OCR is installed and the selected language data is available."
        ) from exc
    return {"text": text.strip(), "method": "tesseract_ocr", "pages": 1}


def _read_pdf(path: Path, language: str) -> dict[str, Any]:
    try:
        import pdfplumber
    except ImportError as exc:
        raise DocumentReadError("PDF support is missing. Install pdfplumber.") from exc

    page_texts: list[str] = []
    try:
        with pdfplumber.open(path) as pdf:
            for page in pdf.pages:
                page_texts.append((page.extract_text() or "").strip())
    except Exception as exc:
        raise DocumentReadError(f"Could not read PDF: {exc}") from exc

    text = "\n".join(t for t in page_texts if t).strip()
    if text:
        return {"text": text, "method": "pdf_text", "pages": len(page_texts)}

    # Scanned PDF fallback: optional because Poppler is an OS dependency.
    try:
        from pdf2image import convert_from_path
        import pytesseract
        images = convert_from_path(str(path))
        text = "\n".join(pytesseract.image_to_string(img, lang=language) for img in images).strip()
        return {"text": text, "method": "pdf_page_ocr", "pages": len(images)}
    except ImportError as exc:
        raise DocumentReadError(
            "This PDF appears to be scanned. Install pdf2image and Tesseract, plus Poppler for your operating system, to OCR scanned PDFs."
        ) from exc
    except Exception as exc:
        raise DocumentReadError(
            "Scanned PDF OCR failed. Check Tesseract language data and Poppler installation."
        ) from exc
