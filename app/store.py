"""In-memory lead store with an append-only audit log.

v1 keeps everything in process memory so the demo runs with zero
infrastructure. The SPEC swaps this for Postgres without touching callers.
"""

from __future__ import annotations

import secrets
from threading import Lock

from .models import AuditEvent, Lead


class LeadStore:
    def __init__(self) -> None:
        self._leads: dict[str, Lead] = {}
        self._by_hash: dict[str, str] = {}  # dedupe_key -> lead_id
        self._lock = Lock()

    @staticmethod
    def new_id() -> str:
        return f"ld_{secrets.token_hex(4)}"

    def add(self, lead: Lead) -> Lead:
        with self._lock:
            self._leads[lead.id] = lead
            if lead.dedupe_key:
                self._by_hash[lead.dedupe_key] = lead.id
        return lead

    def get(self, lead_id: str) -> Lead | None:
        return self._leads.get(lead_id)

    def find_by_hash(self, dedupe_key: str) -> Lead | None:
        lead_id = self._by_hash.get(dedupe_key)
        return self._leads.get(lead_id) if lead_id else None

    def list(self, tag: str | None = None, status: str | None = None) -> list[Lead]:
        leads = sorted(self._leads.values(), key=lambda x: x.received_at, reverse=True)
        if tag:
            leads = [x for x in leads if x.tag == tag]
        if status:
            leads = [x for x in leads if x.status.value == status]
        return leads

    def append_audit(self, lead_id: str, event: str, **detail) -> None:
        with self._lock:
            lead = self._leads.get(lead_id)
            if lead is not None:
                lead.audit_log.append(AuditEvent(event=event, detail=detail))


store = LeadStore()
