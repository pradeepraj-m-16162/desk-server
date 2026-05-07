"""Extract plain text from uploaded use case documents."""
from __future__ import annotations

import io
from pathlib import Path
from typing import Tuple


class UnsupportedDocumentError(ValueError):
    """Raised when the uploaded file type cannot be parsed."""


SUPPORTED_EXTENSIONS = {".txt", ".md", ".markdown", ".pdf", ".docx"}


def extract_text(filename: str, data: bytes) -> Tuple[str, str]:
    """Return ``(extracted_text, detected_kind)`` for an uploaded document.

    Supported kinds: ``txt``, ``md``, ``pdf``, ``docx``.
    """
    suffix = Path(filename).suffix.lower()

    if suffix in {".txt"}:
        return _decode_text(data), "txt"
    if suffix in {".md", ".markdown"}:
        return _decode_text(data), "md"
    if suffix == ".pdf":
        return _extract_pdf(data), "pdf"
    if suffix == ".docx":
        return _extract_docx(data), "docx"

    raise UnsupportedDocumentError(
        f"Unsupported file type '{suffix}'. "
        f"Supported types: {', '.join(sorted(SUPPORTED_EXTENSIONS))}"
    )


def _decode_text(data: bytes) -> str:
    for encoding in ("utf-8", "utf-16", "latin-1"):
        try:
            return data.decode(encoding)
        except UnicodeDecodeError:
            continue
    return data.decode("utf-8", errors="replace")


def _extract_pdf(data: bytes) -> str:
    from pypdf import PdfReader  # imported lazily to keep startup cheap

    reader = PdfReader(io.BytesIO(data))
    pages = []
    for page in reader.pages:
        try:
            pages.append(page.extract_text() or "")
        except Exception:
            pages.append("")
    return "\n\n".join(p.strip() for p in pages if p and p.strip())


def _extract_docx(data: bytes) -> str:
    from docx import Document  # python-docx

    doc = Document(io.BytesIO(data))
    parts: list[str] = []
    for para in doc.paragraphs:
        text = para.text.strip()
        if text:
            parts.append(text)
    for table in doc.tables:
        for row in table.rows:
            cells = [cell.text.strip() for cell in row.cells if cell.text.strip()]
            if cells:
                parts.append(" | ".join(cells))
    return "\n".join(parts)
