"""API and domain models."""

from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


def _now() -> datetime:
    return datetime.now(timezone.utc)


class LeadStatus(str, Enum):
    routed = "routed"          # passed the confidence gate (or human-approved)
    review = "review"          # held for a human (low confidence)
    rejected = "rejected"      # discarded by a human (spam/irrelevant)


class Extraction(BaseModel):
    fields: dict[str, Any] = Field(default_factory=dict)
    confidence: float = 0.0
    model: str = "fallback"
    low_confidence_fields: list[str] = Field(default_factory=list)


class AuditEvent(BaseModel):
    event: str
    detail: dict[str, Any] = Field(default_factory=dict)
    at: datetime = Field(default_factory=_now)


class Lead(BaseModel):
    id: str
    source: str
    received_at: datetime = Field(default_factory=_now)
    extraction: Extraction
    tag: str | None = None
    rule_matched: str | None = None
    status: LeadStatus
    dedupe_key: str | None = None
    audit_log: list[AuditEvent] = Field(default_factory=list)


class ManualIngestText(BaseModel):
    """Raw-text manual ingestion (used when not uploading a file)."""

    source: str = "manual"
    text: str


class CorrectionRequest(BaseModel):
    """Human-corrected field values from the review queue."""

    fields: dict[str, Any]


class RejectRequest(BaseModel):
    reason: str | None = None
