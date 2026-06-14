"""Schema-enforced extraction.

Design (matches SPEC's lean, small-model-first stance):
  * A small model fills a JSON schema derived from the pack. Nothing free-form.
  * If no model is configured, a deterministic regex/keyword extractor runs so
    the whole system works offline with zero spend.
  * Confidence is reported overall and per field. Low-confidence fields are
    flagged; the API decides routing vs. the human review queue.
"""

from __future__ import annotations

import json
from typing import Any

from . import matchers
from .config import Pack, SchemaField
from .models import Extraction


def extract(text: str, pack: Pack, model: str | None, api_key: str | None) -> Extraction:
    if model:
        try:
            return _extract_with_llm(text, pack, model, api_key)
        except Exception as exc:  # noqa: BLE001 - degrade gracefully, never crash intake
            fallback = _extract_fallback(text, pack)
            fallback.model = f"fallback (llm error: {type(exc).__name__})"
            return fallback
    return _extract_fallback(text, pack)


# --------------------------------------------------------------------------- #
# LLM path
# --------------------------------------------------------------------------- #
def _json_schema(pack: Pack) -> dict[str, Any]:
    props: dict[str, Any] = {}
    for name, f in pack.extraction_schema.items():
        props[name] = _field_schema(f)
    # The model also self-reports per-field confidence in a parallel object.
    return {
        "type": "object",
        "properties": {
            "fields": {"type": "object", "properties": props},
            "field_confidence": {
                "type": "object",
                "properties": {n: {"type": "number"} for n in pack.extraction_schema},
            },
        },
        "required": ["fields", "field_confidence"],
    }


def _field_schema(f: SchemaField) -> dict[str, Any]:
    if f.type == "array":
        return {"type": "array", "items": {"type": f.items or "string"}}
    if f.type == "number":
        return {"type": "number"}
    return {"type": "string"}


def _extract_with_llm(text: str, pack: Pack, model: str, api_key: str | None) -> Extraction:
    import litellm

    field_lines = "\n".join(
        f"  - {n} ({f.type}{', required' if f.required else ''})"
        f"{': ' + f.description if f.description else ''}"
        for n, f in pack.extraction_schema.items()
    )
    system = (
        "You extract structured data from inbound business messages. "
        "Return ONLY the requested fields. If a field is not present, use null "
        "(or [] for arrays). Never invent values. Also return field_confidence "
        "in [0,1] for each field reflecting how certain you are."
    )
    user = f"Fields to extract:\n{field_lines}\n\nMessage:\n\"\"\"\n{text}\n\"\"\""

    kwargs: dict[str, Any] = {
        "model": model,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        "temperature": 0,
        "response_format": {
            "type": "json_schema",
            "json_schema": {"name": "extraction", "schema": _json_schema(pack)},
        },
    }
    if api_key:
        kwargs["api_key"] = api_key

    resp = litellm.completion(**kwargs)
    payload = json.loads(resp.choices[0].message.content)

    fields = _coerce_fields(payload.get("fields", {}), pack)
    field_conf = payload.get("field_confidence", {}) or {}
    confidence, low = _score(fields, field_conf, pack)
    return Extraction(
        fields=fields, confidence=confidence, model=model, low_confidence_fields=low
    )


# --------------------------------------------------------------------------- #
# Deterministic fallback (no API key, no spend)
# --------------------------------------------------------------------------- #
def _extract_fallback(text: str, pack: Pack) -> Extraction:
    """Schema-driven: run whatever generic matcher each field declares.

    Fields with no `match` hint stay empty in fallback mode (they rely on the
    LLM), which correctly lowers confidence and sends the lead to review.
    """
    found: dict[str, Any] = {}
    conf: dict[str, float] = {}
    for name, field in pack.extraction_schema.items():
        value, c = matchers.run(field, text)
        if value not in (None, "", []):
            found[name] = value
            conf[name] = c

    fields = _coerce_fields(found, pack)
    field_conf = {k: conf.get(k, 0.0) for k in fields}
    confidence, low = _score(fields, field_conf, pack)
    return Extraction(
        fields=fields, confidence=confidence, model="fallback", low_confidence_fields=low
    )


# --------------------------------------------------------------------------- #
# Shared
# --------------------------------------------------------------------------- #
def _coerce_fields(raw: dict[str, Any], pack: Pack) -> dict[str, Any]:
    """Force values to match the declared types; drop unknown keys."""
    out: dict[str, Any] = {}
    for name, f in pack.extraction_schema.items():
        val = raw.get(name)
        if val in (None, "", []):
            continue
        if f.type == "number":
            try:
                val = float(val)
            except (TypeError, ValueError):
                continue
        elif f.type == "array":
            if not isinstance(val, list):
                val = [val]
            val = [str(x) for x in val]
        else:
            val = str(val)
        out[name] = val
    return out


def _score(
    fields: dict[str, Any], field_conf: dict[str, Any], pack: Pack
) -> tuple[float, list[str]]:
    """Overall confidence = mean confidence of required fields.

    A missing required field counts as zero. Fields below 0.6 are flagged for
    the review queue.
    """
    required = pack.required_fields or list(pack.extraction_schema)
    scores: list[float] = []
    low: list[str] = []
    for name in required:
        c = float(field_conf.get(name, 0.0)) if name in fields else 0.0
        scores.append(c)
        if c < 0.6:
            low.append(name)
    overall = round(sum(scores) / len(scores), 3) if scores else 0.0
    return overall, low
