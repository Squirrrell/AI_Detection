"""Extract plain text from supported document formats."""

from __future__ import annotations

import io
import re
from pathlib import Path

from docx import Document
from pypdf import PdfReader

ALLOWED_EXTENSIONS = {".txt", ".md", ".pdf", ".docx"}
MAX_FILE_BYTES = 10 * 1024 * 1024
PREVIEW_LENGTH = 300


def get_extension(filename: str | None) -> str:
    if not filename:
        return ""
    return Path(filename).suffix.lower()


def validate_file(filename: str | None, content: bytes) -> str:
    ext = get_extension(filename)
    if ext not in ALLOWED_EXTENSIONS:
        allowed = ", ".join(sorted(ALLOWED_EXTENSIONS))
        raise ValueError(f"Unsupported file type '{ext or 'unknown'}'. Allowed: {allowed}")

    if len(content) > MAX_FILE_BYTES:
        raise ValueError(f"File exceeds maximum size of {MAX_FILE_BYTES // (1024 * 1024)} MB.")

    if not content:
        raise ValueError("File is empty.")

    return ext


def normalize_text(text: str) -> str:
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def _extract_plain_text(content: bytes) -> str:
    return content.decode("utf-8", errors="replace")


def _extract_pdf_text(content: bytes) -> str:
    reader = PdfReader(io.BytesIO(content))
    pages = [page.extract_text() or "" for page in reader.pages]
    return "\n".join(pages)


def _extract_docx_text(content: bytes) -> str:
    document = Document(io.BytesIO(content))
    paragraphs = [p.text for p in document.paragraphs if p.text.strip()]
    return "\n".join(paragraphs)


def extract_text(filename: str | None, content: bytes) -> str:
    ext = validate_file(filename, content)

    if ext in {".txt", ".md"}:
        text = _extract_plain_text(content)
    elif ext == ".pdf":
        text = _extract_pdf_text(content)
    elif ext == ".docx":
        text = _extract_docx_text(content)
    else:
        raise ValueError(f"Unsupported file type: {ext}")

    text = normalize_text(text)
    if not text:
        raise ValueError("No readable text could be extracted from this file.")

    return text


def file_type_label(ext: str) -> str:
    return ext.lstrip(".").lower()


def build_preview(text: str, length: int = PREVIEW_LENGTH) -> str:
    preview = text[:length].strip()
    if len(text) > length:
        preview += "..."
    return preview
