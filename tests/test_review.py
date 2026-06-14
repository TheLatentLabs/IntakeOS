"""Review-queue resolution: approve / correct / reject."""

from __future__ import annotations

import pytest

from app.models import LeadStatus
from app.pipeline import (
    NotInReview,
    approve_lead,
    correct_lead,
    process,
    reject_lead,
)


def _held(sparse_message):
    lead = process(sparse_message, source="test")
    assert lead.status == LeadStatus.review
    return lead


def test_approve_routes_lead(sparse_message):
    lead = _held(sparse_message)
    resolved = approve_lead(lead.id)
    assert resolved.status == LeadStatus.routed
    assert "review_approved" in [e.event for e in resolved.audit_log]


def test_correct_updates_fields_and_routes(sparse_message):
    lead = _held(sparse_message)
    resolved = correct_lead(
        lead.id,
        {"name": "Fixed Name", "email": "fixed@example.com", "years_experience": 7, "skills": ["java"]},
    )
    assert resolved.status == LeadStatus.routed
    assert resolved.extraction.fields["email"] == "fixed@example.com"
    assert resolved.tag == "HOT"  # 7 yrs + java
    events = [e.event for e in resolved.audit_log]
    assert "review_corrected" in events


def test_correction_is_logged_with_before_and_after(sparse_message):
    lead = _held(sparse_message)
    correct_lead(lead.id, {"email": "fixed@example.com"})
    corrected_event = next(e for e in lead.audit_log if e.event == "review_corrected")
    assert "before" in corrected_event.detail
    assert corrected_event.detail["corrected_fields"]["email"] == "fixed@example.com"


def test_reject_sets_status(sparse_message):
    lead = _held(sparse_message)
    resolved = reject_lead(lead.id, reason="spam")
    assert resolved.status == LeadStatus.rejected
    rej = next(e for e in resolved.audit_log if e.event == "review_rejected")
    assert rej.detail["reason"] == "spam"


def test_cannot_resolve_already_routed_lead(strong_resume):
    lead = process(strong_resume, source="test")  # routes immediately
    assert lead.status == LeadStatus.routed
    with pytest.raises(NotInReview):
        approve_lead(lead.id)
