"""Generic, vertical-agnostic fallback matchers."""

from __future__ import annotations

from app import matchers
from app.config import SchemaField


def test_email_matcher():
    f = SchemaField(type="string", match="email")
    val, conf = matchers.run(f, "reach me at jane.doe@example.com please")
    assert val == "jane.doe@example.com"
    assert conf == 0.95


def test_phone_matcher():
    f = SchemaField(type="string", match="phone")
    val, _ = matchers.run(f, "call +91 98765 43210 anytime")
    assert "98765" in val


def test_title_line_matcher():
    f = SchemaField(type="string", match="title_line")
    val, _ = matchers.run(f, "Priya Sharma\nsome other text\n")
    assert val == "Priya Sharma"


def test_keywords_matcher_array():
    f = SchemaField(type="array", match="keywords", options=["java", "python", "go"])
    val, _ = matchers.run(f, "I know Java and Python well")
    assert sorted(val) == ["java", "python"]


def test_keywords_matcher_string_returns_first():
    f = SchemaField(type="string", match="keywords", options=["villa", "apartment"])
    val, _ = matchers.run(f, "interested in a villa")
    assert val == "villa"


def test_number_matcher_with_anchor():
    f = SchemaField(type="number", match="number", near=["year"])
    val, _ = matchers.run(f, "6 years of experience")
    assert val == 6.0


def test_number_matcher_anchor_after_keyword():
    f = SchemaField(type="number", match="number", near=["budget"])
    val, _ = matchers.run(f, "my budget is 5000000 rupees")
    assert val == 5000000.0


def test_no_match_hint_returns_none():
    f = SchemaField(type="string")  # no `match`
    val, conf = matchers.run(f, "anything here")
    assert val is None
    assert conf == 0.0


def test_near_string_is_coerced_to_list():
    f = SchemaField(type="number", match="number", near="year")
    assert f.near == ["year"]
