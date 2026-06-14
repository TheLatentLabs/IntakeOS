"""End-to-end pipeline: gate, routing, qualification, audit."""

from __future__ import annotations

from app.models import LeadStatus
from app.pipeline import process
from app.store import store


def _events(lead):
    return [e.event for e in lead.audit_log]


def test_strong_resume_routes_hot(strong_resume):
    lead = process(strong_resume, source="test")
    assert lead.status == LeadStatus.routed
    assert lead.tag == "HOT"
    assert lead.rule_matched is not None
    assert _events(lead) == ["extracted", "qualified", "routed"]


def test_junior_resume_routes_warm(junior_resume):
    lead = process(junior_resume, source="test")
    assert lead.status == LeadStatus.routed
    assert lead.tag == "WARM"


def test_sparse_message_held_for_review(sparse_message):
    lead = process(sparse_message, source="test")
    assert lead.status == LeadStatus.review
    assert lead.tag is None
    assert _events(lead) == ["extracted", "held_for_review"]


def test_lead_is_persisted_in_store(strong_resume):
    lead = process(strong_resume, source="test")
    assert store.get(lead.id) is lead


def test_audit_log_records_confidence(strong_resume):
    lead = process(strong_resume, source="test")
    extracted = lead.audit_log[0]
    assert extracted.event == "extracted"
    assert "confidence" in extracted.detail
