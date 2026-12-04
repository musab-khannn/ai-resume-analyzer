"""Turn uploaded resume files (PDF, DOCX, TXT) into clean plain text."""

import io
import re

from docx import Document
from pypdf import PdfReader

SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".txt"}


class UnsupportedFileError(ValueError):
    """Raised when a file type cannot be parsed."""


def _extension(filename: str) -> str:
    match = re.search(r"\.[A-Za-z0-9]+$", filename or "")
    return match.group(0).lower() if match else ""


def normalize_text(text: str) -> str:
    """Collapse whitespace, drop non-printable characters, keep line breaks meaningful."""
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"[^\S\n]+", " ", text)  # runs of spaces/tabs -> one space
    text = re.sub(r"[\x00-\x08\x0b-\x1f\x7f]", "", text)
    text = re.sub(r"\n\s*\n+", "\n\n", text)  # at most one blank line
    return text.strip()


def _pdf_to_text(data: bytes) -> str:
    reader = PdfReader(io.BytesIO(data))
    return "\n".join(page.extract_text() or "" for page in reader.pages)


def _docx_to_text(data: bytes) -> str:
    document = Document(io.BytesIO(data))
    parts = [p.text for p in document.paragraphs]
    for table in document.tables:
        for row in table.rows:
            parts.append(" | ".join(cell.text for cell in row.cells))
    return "\n".join(parts)


def extract_text(filename: str, data: bytes) -> str:
    """Return normalized text for a supported resume file."""
    ext = _extension(filename)
    if ext not in SUPPORTED_EXTENSIONS:
        raise UnsupportedFileError(
            f"Unsupported file type '{ext or 'unknown'}'. Use PDF, DOCX or TXT."
        )
    if ext == ".pdf":
        raw = _pdf_to_text(data)
    elif ext == ".docx":
        raw = _docx_to_text(data)
    else:
        raw = data.decode("utf-8", errors="ignore")
    return normalize_text(raw)
