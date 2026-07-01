import io
import os
from pathlib import Path
from typing import Optional

from PIL import Image
import pytesseract

try:
    from pdf2image import convert_from_bytes
except Exception:
    convert_from_bytes = None

from ..domain import Document


def _get_poppler_path() -> Optional[str]:
    value = os.environ.get("POPPLER_PATH")
    if not value:
        return None

    path = Path(value).expanduser()
    if path.is_file():
        return str(path.parent)
    if path.is_dir():
        return str(path)
    raise RuntimeError(
        f"POPPLER_PATH is set to '{value}', but that path does not exist. "
        "Install Poppler and set POPPLER_PATH to the bin directory or add it to PATH."
    )


def _ocr_image(img: Image.Image) -> str:
    return pytesseract.image_to_string(img)


def parse_document(file_bytes: bytes, filename: str) -> Document:
    """Parse PDF or image bytes and return a Document with extracted text.

    This function uses pdf2image + pytesseract for PDF -> image -> OCR.
    """
    lower = filename.lower()
    text_parts = []
    metadata = {"filename": filename}

    if lower.endswith('.pdf'):
        if convert_from_bytes is None:
            raise RuntimeError("pdf2image is required to parse PDF files. Install pdf2image and poppler.")
        poppler_path = _get_poppler_path()
        images = (
            convert_from_bytes(file_bytes, poppler_path=poppler_path)
            if poppler_path
            else convert_from_bytes(file_bytes)
        )
        for img in images:
            text_parts.append(_ocr_image(img))
    else:
        # Assume image
        img = Image.open(io.BytesIO(file_bytes))
        text_parts.append(_ocr_image(img))

    combined = "\n\n".join(text_parts)
    return Document(filename=filename, text=combined, metadata=metadata)


def get_poppler_path() -> Optional[str]:
    """Return a normalized Poppler path if POPPLER_PATH is configured."""
    return _get_poppler_path()
