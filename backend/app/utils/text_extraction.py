"""
Extracts plain text from supported document types (.pdf, .docx, .txt, .md).
"""
import io

from docx import Document as DocxDocument
from pypdf import PdfReader

SUPPORTED_CONTENT_TYPES = {
    "application/pdf",
    "text/plain",
    "text/markdown",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
}


class UnsupportedFileTypeError(Exception):
    pass


def extract_text(filename: str, content_type: str, raw_bytes: bytes) -> str:
    lower_name = filename.lower()

    if content_type == "application/pdf" or lower_name.endswith(".pdf"):
        return _extract_pdf(raw_bytes)

    if lower_name.endswith(".docx") or content_type.endswith("wordprocessingml.document"):
        return _extract_docx(raw_bytes)

    if lower_name.endswith((".txt", ".md")) or content_type.startswith("text/"):
        return raw_bytes.decode("utf-8", errors="ignore")

    raise UnsupportedFileTypeError(
        f"Unsupported file type: {content_type or lower_name}. "
        "Supported types: .pdf, .docx, .txt, .md"
    )


def _extract_pdf(raw_bytes: bytes) -> str:
    reader = PdfReader(io.BytesIO(raw_bytes))
    pages = [page.extract_text() or "" for page in reader.pages]
    return "\n\n".join(pages)


def _extract_docx(raw_bytes: bytes) -> str:
    doc = DocxDocument(io.BytesIO(raw_bytes))
    return "\n".join(p.text for p in doc.paragraphs)
