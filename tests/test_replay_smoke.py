"""Tiny production-style replay smoke tests.

This is intentionally NOT a large golden dataset. It is a small set of inline
cases that protect the most important product promises across verticals:
clear leads route, weak leads go to review, and pack swapping stays safe.
"""

from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager

import pytest

from app.config import get_pack, get_settings
from app.pipeline import process
from app.store import store


CASES = [
    {
        "id": "recruiting_hot",
        "pack": "packs/recruiting.yaml",
        "text": (
            "Priya Sharma\n"
            "priya.sharma@example.com\n"
            "+91 98765 43210\n"
            "Senior Software Engineer with 6 years of experience.\n"
            "Skills: Java, Spring Boot, AWS, Docker\n"
        ),
        "expected_status": "routed",
        "expected_tag": "HOT",
        "expected_fields": {"email": "priya.sharma@example.com", "years_experience": 6.0},
    },
    {
        "id": "recruiting_warm",
        "pack": "packs/recruiting.yaml",
        "text": (
            "Rahul Verma\n"
            "rahul.verma@example.com\n"
            "+91 90000 11111\n"
            "Backend developer with 3 years of experience.\n"
            "Skills: Python, Django, PostgreSQL\n"
        ),
        "expected_status": "routed",
        "expected_tag": "WARM",
        "expected_fields": {"email": "rahul.verma@example.com", "years_experience": 3.0},
    },
    {
        "id": "recruiting_review_missing_required",
        "pack": "packs/recruiting.yaml",
        "text": "Interested in the job. Details attached. Thanks.",
        "expected_status": "review",
        "expected_tag": None,
        "expected_fields": {},
    },
    {
        "id": "real_estate_hot",
        "pack": "packs/real_estate.yaml",
        "text": (
            "Anil Kumar\n"
            "+91 99887 76655\n"
            "Looking for a villa in Whitefield. Budget is 12000000. "
            "Want to move immediately.\n"
        ),
        "expected_status": "routed",
        "expected_tag": "HOT",
        "expected_fields": {"phone": "+91 99887 76655", "budget": 12000000.0},
    },
    {
        "id": "real_estate_review_missing_phone",
        "pack": "packs/real_estate.yaml",
        "text": "Need an apartment in Koramangala. Budget is 6000000. This month.",
        "expected_status": "review",
        "expected_tag": None,
        "expected_fields": {"budget": 6000000.0, "location": "koramangala"},
    },
]


@contextmanager
def _active_pack(monkeypatch: pytest.MonkeyPatch, pack_path: str) -> Iterator[None]:
    monkeypatch.setenv("INTAKEOS_PACK", pack_path)
    get_settings.cache_clear()
    get_pack.cache_clear()
    store._leads.clear()
    store._by_hash.clear()
    try:
        yield
    finally:
        monkeypatch.delenv("INTAKEOS_PACK", raising=False)
        get_settings.cache_clear()
        get_pack.cache_clear()
        store._leads.clear()
        store._by_hash.clear()


@pytest.mark.parametrize("case", CASES, ids=[c["id"] for c in CASES])
def test_replay_smoke_cases(monkeypatch, case):
    with _active_pack(monkeypatch, case["pack"]):
        lead = process(case["text"], source=f"replay:{case['id']}")

    assert lead.status.value == case["expected_status"]
    assert lead.tag == case["expected_tag"]
    for field, expected in case["expected_fields"].items():
        assert lead.extraction.fields[field] == expected

    events = [event.event for event in lead.audit_log]
    assert events[0] == "extracted"
    if case["expected_status"] == "review":
        assert "held_for_review" in events
    else:
        assert "qualified" in events
        assert "routed" in events
