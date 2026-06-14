"""Generic, vertical-agnostic fallback matchers.

These run when no LLM is configured. The engine knows only these primitives;
each pack declares which primitive (if any) a field uses via `match:`. There is
deliberately NO domain knowledge here (no "skills", no "budget") - that lives in
the per-client pack, keeping the engine fully generic.
"""

from __future__ import annotations

import re
from typing import Any

from .config import SchemaField

EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
PHONE_RE = re.compile(r"(?:\+?\d[\d\s().-]{7,}\d)")
NUMBER_RE = re.compile(r"\d[\d,]*(?:\.\d+)?")

# Rough reliability of each matcher, used as the field's fallback confidence.
CONFIDENCE: dict[str, float] = {
    "email": 0.95,
    "phone": 0.85,
    "title_line": 0.8,
    "keywords": 0.8,
    "number": 0.8,
}


def run(field: SchemaField, text: str) -> tuple[Any, float]:
    """Return (value, confidence). Value is None when nothing is found."""
    matcher = field.match
    if matcher is None:
        return None, 0.0
    value = _DISPATCH[matcher](field, text)
    if value in (None, "", []):
        return None, 0.0
    return value, CONFIDENCE.get(matcher, 0.5)


def _match_email(_field: SchemaField, text: str) -> Any:
    m = EMAIL_RE.search(text)
    return m.group(0) if m else None


def _match_phone(_field: SchemaField, text: str) -> Any:
    m = PHONE_RE.search(text)
    return m.group(0).strip() if m else None


def _match_title_line(_field: SchemaField, text: str) -> Any:
    """First short Title-Case line with no digits/@ - a decent name heuristic."""
    for line in (ln.strip() for ln in text.splitlines()):
        if not line or "@" in line or any(c.isdigit() for c in line):
            continue
        words = line.split()
        if 1 < len(words) <= 4 and all(w[:1].isupper() for w in words):
            return line
    return None


def _match_keywords(field: SchemaField, text: str) -> Any:
    """Return which of the pack-provided `options` appear in the text."""
    options = field.options or []
    low = text.lower()
    hits = [o for o in options if o.lower() in low]
    if not hits:
        return None
    return hits if field.type == "array" else hits[0]


def _match_number(field: SchemaField, text: str) -> Any:
    """A number, optionally anchored near a keyword (e.g. '6 years')."""
    anchors = field.near or []
    for kw in anchors:
        kw_re = re.escape(kw)
        m = re.search(rf"(\d[\d,]*(?:\.\d+)?)\s*\+?\s*{kw_re}", text, re.IGNORECASE)
        if not m:
            m = re.search(rf"{kw_re}[^\d]{{0,15}}(\d[\d,]*(?:\.\d+)?)", text, re.IGNORECASE)
        if m:
            return float(m.group(1).replace(",", ""))
    if anchors:
        return None
    m = NUMBER_RE.search(text)
    return float(m.group(0).replace(",", "")) if m else None


_DISPATCH = {
    "email": _match_email,
    "phone": _match_phone,
    "title_line": _match_title_line,
    "keywords": _match_keywords,
    "number": _match_number,
}
