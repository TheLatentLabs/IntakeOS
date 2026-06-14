"""Qualification rules engine."""

from __future__ import annotations

from app.qualification import qualify


def test_hot_rule(pack):
    fields = {"years_experience": 6.0, "skills": ["java", "aws"]}
    tag, rule = qualify(fields, pack)
    assert tag == "HOT"
    assert "java" in rule


def test_warm_rule(pack):
    fields = {"years_experience": 3.0, "skills": ["python"]}
    tag, rule = qualify(fields, pack)
    assert tag == "WARM"


def test_cold_default(pack):
    fields = {"years_experience": 1.0, "skills": ["excel"]}
    tag, rule = qualify(fields, pack)
    assert tag == "COLD"
    assert rule == "default"


def test_missing_fields_do_not_crash(pack):
    # No experience/skills present -> rules referencing them just don't match,
    # falls through to default.
    tag, rule = qualify({}, pack)
    assert tag == "COLD"


def test_first_matching_rule_wins(pack):
    # 6 yrs + java matches HOT before the WARM (>=2) rule.
    fields = {"years_experience": 6.0, "skills": ["java"]}
    tag, _ = qualify(fields, pack)
    assert tag == "HOT"
