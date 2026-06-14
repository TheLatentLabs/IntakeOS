"""Pack loading and validation."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from app.config import Pack, load_pack


def test_loads_recruiting_pack():
    pack = load_pack("packs/recruiting.yaml")
    assert pack.client == "acme-staffing"
    assert pack.confidence_threshold == 0.85
    assert "email" in pack.extraction_schema
    assert pack.extraction_schema["email"].required is True
    assert pack.extraction_schema["skills"].type == "array"


def test_required_fields_helper():
    pack = load_pack("packs/recruiting.yaml")
    assert set(pack.required_fields) == {"name", "email"}


def test_qualification_rules_parsed_with_if_alias():
    pack = load_pack("packs/recruiting.yaml")
    rules = pack.qualification.rules
    assert rules[0].if_ == "years_experience >= 5 and 'java' in skills"
    assert rules[0].tag == "HOT"
    assert rules[-1].default == "COLD"


def test_empty_schema_rejected():
    with pytest.raises(ValidationError):
        Pack(client="x", extraction_schema={})


def test_match_hints_parsed():
    pack = load_pack("packs/recruiting.yaml")
    assert pack.extraction_schema["email"].match == "email"
    assert pack.extraction_schema["name"].match == "title_line"
    assert pack.extraction_schema["years_experience"].near == ["year", "yr"]
    assert "java" in pack.extraction_schema["skills"].options
