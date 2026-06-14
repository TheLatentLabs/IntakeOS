"""The intake pipeline + review-queue actions: the deterministic spine.

AI is used inside (extraction) but the confidence gate, routing decision, and
human-review resolution all live here - auditable and predictable.
"""

from __future__ import annotations

import hashlib
import logging

from .config import Pack, get_pack, get_settings
from .extraction import extract
from .models import Lead, LeadStatus
from .qualification import qualify
from .store import store

logger = logging.getLogger("intakeos")


class LeadNotFound(Exception):
    pass


class NotInReview(Exception):
    pass


def _dedupe_key(source: str, text: str) -> str:
    return hashlib.sha256(f"{source}\n{text}".encode("utf-8")).hexdigest()


def process(text: str, source: str) -> Lead:
    pack = get_pack()
    settings = get_settings()

    # Idempotent ingestion: identical (source, content) must not create a
    # duplicate lead (email retries, webhook double-fires).
    key = _dedupe_key(source, text)
    existing = store.find_by_hash(key)
    if existing is not None:
        store.append_audit(existing.id, "duplicate_ignored", source=source)
        logger.info("duplicate ignored for %s (lead %s)", source, existing.id)
        return existing

    lead = Lead(
        id=store.new_id(),
        source=source,
        extraction=extract(text, pack, settings.model, settings.api_key),
        status=LeadStatus.review,  # default until the gate clears it
        dedupe_key=key,
    )
    store.add(lead)
    store.append_audit(
        lead.id,
        "extracted",
        confidence=lead.extraction.confidence,
        model=lead.extraction.model,
        low_confidence_fields=lead.extraction.low_confidence_fields,
    )
    logger.info(
        "extracted lead %s from %s (confidence=%.3f, model=%s)",
        lead.id, source, lead.extraction.confidence, lead.extraction.model,
    )

    # Confidence gate: below threshold -> hold for human review, do not route.
    if lead.extraction.confidence < pack.confidence_threshold:
        store.append_audit(
            lead.id,
            "held_for_review",
            threshold=pack.confidence_threshold,
            confidence=lead.extraction.confidence,
        )
        logger.info("lead %s held for review", lead.id)
        return lead

    return _qualify_and_route(lead, pack)


def _qualify_and_route(lead: Lead, pack: Pack) -> Lead:
    tag, rule = qualify(lead.extraction.fields, pack)
    lead.tag = tag
    lead.rule_matched = rule
    lead.status = LeadStatus.routed
    store.append_audit(lead.id, "qualified", tag=tag, rule_matched=rule)
    store.append_audit(lead.id, "routed", status="routed")
    logger.info("lead %s routed as %s", lead.id, tag)
    return lead


# --------------------------------------------------------------------------- #
# Review-queue resolution
# --------------------------------------------------------------------------- #
def _require_review(lead_id: str) -> Lead:
    lead = store.get(lead_id)
    if lead is None:
        raise LeadNotFound(lead_id)
    if lead.status != LeadStatus.review:
        raise NotInReview(lead_id)
    return lead


def approve_lead(lead_id: str) -> Lead:
    """Approve a held lead as-is -> qualify + route."""
    lead = _require_review(lead_id)
    store.append_audit(lead_id, "review_approved")
    return _qualify_and_route(lead, get_pack())


def correct_lead(lead_id: str, corrected: dict) -> Lead:
    """Apply human corrections, then qualify + route.

    The correction is logged - this per-client correction history is the
    long-term tuning signal (SPEC: the `corrected_fields` moat).
    """
    lead = _require_review(lead_id)
    before = dict(lead.extraction.fields)
    lead.extraction.fields.update(corrected)
    lead.extraction.low_confidence_fields = []
    store.append_audit(
        lead_id, "review_corrected", before=before, corrected_fields=corrected
    )
    logger.info("lead %s corrected: %s", lead_id, list(corrected))
    return _qualify_and_route(lead, get_pack())


def reject_lead(lead_id: str, reason: str | None = None) -> Lead:
    """Discard a held lead (spam/irrelevant), logged."""
    lead = _require_review(lead_id)
    lead.status = LeadStatus.rejected
    store.append_audit(lead_id, "review_rejected", reason=reason)
    logger.info("lead %s rejected (%s)", lead_id, reason)
    return lead
