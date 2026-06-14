"""Turn an uploaded attachment into plain text.

PDF and DOCX are half the value (resumes, legal docs). Heavy parser libs are
imported lazily so the service starts even if a parser isn't installed.
"""

from __future__ import annotations

from io import BytesIO


class UnsupportedFileError(ValueError):
    pass


def parse_bytes(content: bytes, filename: str) -> str:
    name = (filename or "").lower()
    if name.endswith(".pdf"):
        return _parse_pdf(content)
    if name.endswith(".docx"):
        return _parse_docx(content)
    if name.endswith((".txt", ".eml", ".md")) or not name:
        return content.decode("utf-8", errors="replace")
    raise UnsupportedFileError(f"Unsupported file type: {filename}")


def _parse_pdf(content: bytes) -> str:
    import fitz  # PyMuPDF

    text_parts: list[str] = []
    with fitz.open(stream=content, filetype="pdf") as doc:
        for page in doc:
            text_parts.append(page.get_text())
    return "\n".join(text_parts).strip()


def _parse_docx(content: bytes) -> str:
    import docx  # python-docx

    document = docx.Document(BytesIO(content))
    return "\n".join(p.text for p in document.paragraphs).strip()
