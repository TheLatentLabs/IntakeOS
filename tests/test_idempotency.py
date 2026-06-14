"""Idempotent ingestion: identical (source, content) must not duplicate."""

from __future__ import annotations

from app.pipeline import process
from app.store import store


def test_duplicate_returns_same_lead(strong_resume):
    first = process(strong_resume, source="gmail:jobs@acme.com")
    second = process(strong_resume, source="gmail:jobs@acme.com")
    assert first.id == second.id
    assert len(store.list()) == 1


def test_duplicate_logs_event(strong_resume):
    first = process(strong_resume, source="gmail:jobs@acme.com")
    process(strong_resume, source="gmail:jobs@acme.com")
    assert "duplicate_ignored" in [e.event for e in first.audit_log]


def test_different_source_is_not_a_duplicate(strong_resume):
    process(strong_resume, source="gmail:a@x.com")
    process(strong_resume, source="webhook:form")
    assert len(store.list()) == 2


def test_different_content_is_not_a_duplicate(strong_resume, junior_resume):
    process(strong_resume, source="same")
    process(junior_resume, source="same")
    assert len(store.list()) == 2
