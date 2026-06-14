"""Deterministic fallback extraction + scoring."""

from __future__ import annotations

from app.extraction import _coerce_fields, _score, extract


def test_extracts_core_fields_from_resume(pack, strong_resume):
    result = extract(strong_resume, pack, model=None, api_key=None)
    f = result.fields
    assert f["email"] == "priya.sharma@example.com"
    assert f["name"] == "Priya Sharma"
    assert f["years_experience"] == 6.0
    assert "java" in f["skills"]
    assert result.model == "fallback"


def test_strong_resume_clears_threshold(pack, strong_resume):
    result = extract(strong_resume, pack, model=None, api_key=None)
    assert result.confidence >= pack.confidence_threshold
    assert result.low_confidence_fields == []


def test_sparse_message_is_low_confidence(pack, sparse_message):
    result = extract(sparse_message, pack, model=None, api_key=None)
    assert result.confidence < pack.confidence_threshold
    # required fields missing -> flagged
    assert "email" in result.low_confidence_fields


def test_coerce_enforces_types(pack):
    raw = {"years_experience": "6", "skills": "java", "email": "a@b.com"}
    out = _coerce_fields(raw, pack)
    assert out["years_experience"] == 6.0          # str -> number
    assert out["skills"] == ["java"]               # scalar -> array
    assert isinstance(out["email"], str)


def test_coerce_drops_empty_and_unknown(pack):
    raw = {"email": "", "skills": [], "unknown_field": "x", "name": "A B"}
    out = _coerce_fields(raw, pack)
    assert "email" not in out
    assert "skills" not in out
    assert "unknown_field" not in out
    assert out["name"] == "A B"


def test_score_missing_required_is_zero(pack):
    # only one of two required fields present
    fields = {"email": "a@b.com"}
    field_conf = {"email": 0.95}
    overall, low = _score(fields, field_conf, pack)
    assert overall < pack.confidence_threshold
    assert "name" in low


def test_llm_error_falls_back(pack, strong_resume):
    # A bogus model with no provider key should fail inside litellm and
    # degrade to the fallback extractor instead of raising.
    result = extract(strong_resume, pack, model="bogus/nope", api_key="x")
    assert result.fields.get("email") == "priya.sharma@example.com"
    assert result.model.startswith("fallback")
