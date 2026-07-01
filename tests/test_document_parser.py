import io
import os
from pathlib import Path

import pytest
from PIL import Image

from kyc_agent.utils.document_parser import parse_document, get_poppler_path


def test_parse_document_image(tmp_path, monkeypatch):
    img_path = tmp_path / "test.png"
    image = Image.new("RGB", (100, 100), color="white")
    image.save(img_path)

    monkeypatch.setattr(
        "kyc_agent.utils.document_parser.pytesseract.image_to_string",
        lambda img: "dummy ocr text",
    )

    with img_path.open("rb") as f:
        document = parse_document(f.read(), "test.png")

    assert document.filename == "test.png"
    assert isinstance(document.text, str)
    assert document.text == "dummy ocr text"


def test_parse_document_pdf(monkeypatch):
    from PIL import Image as PILImage

    image = PILImage.new("RGB", (50, 50), color="white")
    buffer = io.BytesIO()
    image.save(buffer, format="PNG")
    image_bytes = buffer.getvalue()

    def fake_convert_from_bytes(file_bytes, poppler_path=None):
        return [PILImage.open(io.BytesIO(image_bytes))]

    monkeypatch.setattr("kyc_agent.utils.document_parser.convert_from_bytes", fake_convert_from_bytes)
    monkeypatch.setattr(
        "kyc_agent.utils.document_parser.pytesseract.image_to_string",
        lambda img: "fake pdf ocr text",
    )

    document = parse_document(b"fakepdf", "document.pdf")
    assert document.filename == "document.pdf"
    assert document.text == "fake pdf ocr text"


def test_poppler_path_normalization(tmp_path, monkeypatch):
    bin_dir = tmp_path / "poppler-bin"
    bin_dir.mkdir()
    monkeypatch.setenv("POPPLER_PATH", str(bin_dir))
    assert get_poppler_path() == str(bin_dir)

    file_path = bin_dir / "pdftoppm"
    file_path.write_text("")
    monkeypatch.setenv("POPPLER_PATH", str(file_path))
    assert get_poppler_path() == str(bin_dir)


def test_poppler_path_invalid(tmp_path, monkeypatch):
    invalid = tmp_path / "nope"
    monkeypatch.setenv("POPPLER_PATH", str(invalid))
    with pytest.raises(RuntimeError, match="POPPLER_PATH is set to"):
        get_poppler_path()
