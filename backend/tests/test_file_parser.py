import io

import pytest
from docx import Document
from pypdf import PdfWriter

from app.services.file_parser import (
    MAX_FILE_BYTES,
    build_preview,
    extract_text,
    validate_file,
)


def test_extract_txt():
    content = b"Hello world. " * 20
    text = extract_text("sample.txt", content)
    assert "Hello world" in text


def test_extract_md():
    content = b"# Title\n\nSome markdown content here. " * 15
    text = extract_text("readme.md", content)
    assert "markdown" in text


def test_reject_unsupported_extension():
    with pytest.raises(ValueError, match="Unsupported file type"):
        validate_file("malware.exe", b"data")


def test_reject_oversize_file():
    content = b"x" * (MAX_FILE_BYTES + 1)
    with pytest.raises(ValueError, match="exceeds maximum size"):
        validate_file("big.txt", content)


def test_reject_empty_file():
    with pytest.raises(ValueError, match="File is empty"):
        validate_file("empty.txt", b"")


def test_empty_pdf_raises():
    writer = PdfWriter()
    writer.add_blank_page(width=200, height=200)
    buffer = io.BytesIO()
    writer.write(buffer)

    with pytest.raises(ValueError, match="No readable text"):
        extract_text("blank.pdf", buffer.getvalue())


def test_empty_docx_raises():
    document = Document()
    buffer = io.BytesIO()
    document.save(buffer)

    with pytest.raises(ValueError, match="No readable text"):
        extract_text("blank.docx", buffer.getvalue())


def test_extract_docx():
    document = Document()
    document.add_paragraph("This is a test paragraph. " * 30)
    buffer = io.BytesIO()
    document.save(buffer)

    text = extract_text("doc.docx", buffer.getvalue())
    assert "test paragraph" in text


def test_build_preview_truncates():
    text = "word " * 200
    preview = build_preview(text, length=50)
    assert preview.endswith("...")
    assert len(preview) <= 53
