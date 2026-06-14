"""Attachment parsing."""

from __future__ import annotations

from io import BytesIO

import pytest

from app.parsing import UnsupportedFileError, parse_bytes


def test_parse_txt():
    text = parse_bytes(b"hello world", "note.txt")
    assert text == "hello world"


def test_parse_no_extension_treated_as_text():
    assert parse_bytes(b"raw body", "") == "raw body"


def test_unsupported_type_raises():
    with pytest.raises(UnsupportedFileError):
        parse_bytes(b"\x00\x01", "image.png")


def test_parse_docx_roundtrip():
    docx = pytest.importorskip("docx")
    document = docx.Document()
    document.add_paragraph("Priya Sharma")
    document.add_paragraph("priya@example.com")
    buf = BytesIO()
    document.save(buf)

    text = parse_bytes(buf.getvalue(), "resume.docx")
    assert "Priya Sharma" in text
    assert "priya@example.com" in text
