"""IntakeOS API (v1 slice).

Run: uvicorn app.main:app --reload
Docs: http://127.0.0.1:8000/docs
"""

from __future__ import annotations

import logging
from collections import Counter
from statistics import mean

from fastapi import FastAPI, File, Form, HTTPException, UploadFile

from . import __version__
from .config import get_pack, get_settings
from .models import CorrectionRequest, Lead, ManualIngestText, RejectRequest
from .parsing import UnsupportedFileError, parse_bytes
from .pipeline import (
    LeadNotFound,
    NotInReview,
    approve_lead,
    correct_lead,
    process,
    reject_lead,
)
from .store import store

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(levelname)s %(message)s")

app = FastAPI(title="IntakeOS", version=__version__)


@app.get("/health")
def health() -> dict:
    settings = get_settings()
    pack = get_pack()
    return {
        "status": "ok",
        "version": __version__,
        "client": pack.client,
        "extractor": settings.model or "fallback (no model configured)",
        "confidence_threshold": pack.confidence_threshold,
    }


# --------------------------------------------------------------------------- #
# Ingestion
# --------------------------------------------------------------------------- #
@app.post("/api/v1/ingest/manual", response_model=Lead)
async def ingest_manual(
    text: str | None = Form(default=None),
    source: str = Form(default="manual"),
    file: UploadFile | None = File(default=None),
) -> Lead:
    """Manually ingest a lead as raw text (form field) or an uploaded file."""
    if file is not None:
        content = await file.read()
        try:
            text = parse_bytes(content, file.filename or "")
        except UnsupportedFileError as exc:
            raise HTTPException(status_code=415, detail=str(exc)) from exc
        source = f"{source}:{file.filename}"

    if not text or not text.strip():
        raise HTTPException(status_code=400, detail="Provide non-empty 'text' or a 'file'.")

    return process(text, source)


@app.post("/api/v1/ingest/manual/json", response_model=Lead)
def ingest_manual_json(body: ManualIngestText) -> Lead:
    if not body.text.strip():
        raise HTTPException(status_code=400, detail="'text' must be non-empty.")
    return process(body.text, body.source)


# --------------------------------------------------------------------------- #
# Leads
# --------------------------------------------------------------------------- #
@app.get("/api/v1/leads", response_model=list[Lead])
def list_leads(tag: str | None = None, status: str | None = None) -> list[Lead]:
    return store.list(tag=tag, status=status)


@app.get("/api/v1/leads/{lead_id}", response_model=Lead)
def get_lead(lead_id: str) -> Lead:
    lead = store.get(lead_id)
    if lead is None:
        raise HTTPException(status_code=404, detail="Lead not found")
    return lead


# --------------------------------------------------------------------------- #
# Review queue (the human trust layer)
# --------------------------------------------------------------------------- #
@app.get("/api/v1/review", response_model=list[Lead])
def list_review() -> list[Lead]:
    return store.list(status="review")


@app.post("/api/v1/review/{lead_id}/approve", response_model=Lead)
def review_approve(lead_id: str) -> Lead:
    return _resolve(approve_lead, lead_id)


@app.post("/api/v1/review/{lead_id}/correct", response_model=Lead)
def review_correct(lead_id: str, body: CorrectionRequest) -> Lead:
    if not body.fields:
        raise HTTPException(status_code=400, detail="Provide at least one corrected field.")
    return _resolve(lambda lid: correct_lead(lid, body.fields), lead_id)


@app.post("/api/v1/review/{lead_id}/reject", response_model=Lead)
def review_reject(lead_id: str, body: RejectRequest | None = None) -> Lead:
    reason = body.reason if body else None
    return _resolve(lambda lid: reject_lead(lid, reason), lead_id)


def _resolve(action, lead_id: str) -> Lead:
    try:
        return action(lead_id)
    except LeadNotFound as exc:
        raise HTTPException(status_code=404, detail="Lead not found") from exc
    except NotInReview as exc:
        raise HTTPException(
            status_code=409, detail="Lead is not in the review queue"
        ) from exc


# --------------------------------------------------------------------------- #
# Stats
# --------------------------------------------------------------------------- #
@app.get("/api/v1/stats")
def stats() -> dict:
    leads = store.list()
    total = len(leads)
    by_status = Counter(x.status.value for x in leads)
    by_tag = Counter(x.tag for x in leads if x.tag)
    confidences = [x.extraction.confidence for x in leads]
    return {
        "total_leads": total,
        "by_status": dict(by_status),
        "by_tag": dict(by_tag),
        "avg_confidence": round(mean(confidences), 3) if confidences else 0.0,
        "review_rate": round(by_status.get("review", 0) / total, 3) if total else 0.0,
    }
