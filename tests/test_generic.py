"""Proves the engine is generic: the SAME code processes a totally different
vertical (real estate) purely by swapping the pack - no code changes."""

from __future__ import annotations

from app.extraction import extract
from app.qualification import qualify


def test_real_estate_pack_loads(real_estate_pack):
    pack = real_estate_pack
    assert pack.client == "skyline-realty"
    assert "budget" in pack.extraction_schema
    assert pack.required_fields == ["name", "phone"]


def test_engine_extracts_real_estate_lead(real_estate_pack, real_estate_lead):
    result = extract(real_estate_lead, real_estate_pack, model=None, api_key=None)
    f = result.fields
    assert f["name"] == "Anil Kumar"
    assert f["phone"].startswith("+91")
    assert f["budget"] == 12000000.0
    assert f["property_type"] == "villa"
    assert f["location"] == "whitefield"
    assert f["timeline"] == "immediate"


def test_engine_qualifies_real_estate_lead_hot(real_estate_pack, real_estate_lead):
    result = extract(real_estate_lead, real_estate_pack, model=None, api_key=None)
    tag, rule = qualify(result.fields, real_estate_pack)
    assert tag == "HOT"  # budget >= 1cr and immediate


def test_same_extract_function_handles_both_verticals(
    pack, real_estate_pack, strong_resume, real_estate_lead
):
    # Recruiting field that does NOT exist in real estate, and vice-versa.
    recruiting = extract(strong_resume, pack, None, None)
    realty = extract(real_estate_lead, real_estate_pack, None, None)
    assert "skills" in recruiting.fields and "skills" not in realty.fields
    assert "budget" in realty.fields and "budget" not in recruiting.fields
