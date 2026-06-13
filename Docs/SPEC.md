# IntakeOS — Technical Specification

*Architecture, API, tech stack, and build plan.*

---

## 1. Architecture Overview

```
                    INBOUND SOURCES
   ┌──────────┐  ┌──────────┐  ┌───────────┐
   │  Gmail / │  │ WhatsApp │  │ Web Forms │
   │ Outlook  │  │ Business │  │ (webhook) │
   │  (poll/  │  │   API    │  │           │
   │  watch)  │  │ (webhook)│  │           │
   └────┬─────┘  └────┬─────┘  └─────┬─────┘
        │             │              │
        ▼             ▼              ▼
   ┌─────────────────────────────────────────┐
   │            INGESTION LAYER              │
   │  normalize → dedupe → queue             │
   └────────────────────┬────────────────────┘
                        ▼
   ┌─────────────────────────────────────────┐
   │           EXTRACTION PIPELINE           │
   │  parse attachments (PDF/DOCX)           │
   │  → LLM structured extraction            │
   │    (JSON schema enforced, per client)   │
   │  → confidence score                     │
   └────────────────────┬────────────────────┘
                        ▼
              confidence >= threshold?
               │                  │
              YES                 NO
               │                  │
               ▼                  ▼
   ┌──────────────────┐  ┌──────────────────┐
   │  QUALIFICATION   │  │   REVIEW QUEUE   │
   │  rules engine    │  │  human approves/ │
   │  HOT/WARM/COLD   │  │  corrects → logs │
   └────────┬─────────┘  │  correction      │
            │            └────────┬─────────┘
            │                     │ (approved)
            ▼                     ▼
   ┌─────────────────────────────────────────┐
   │            ROUTING LAYER                │
   │  push to destination connector(s)       │
   │  HubSpot / Google Sheets / webhook      │
   └────────────────────┬────────────────────┘
                        ▼
   ┌─────────────────────────────────────────┐
   │          FOLLOW-UP SCHEDULER            │
   │  Celery + Redis: 24h / 72h / custom     │
   │  sequences, retries, stop-on-reply      │
   └─────────────────────────────────────────┘

   Postgres: leads, extractions, audit trail, conversation state
   Every step writes to the audit log.
```

**Deployment model:** one isolated Docker Compose stack per client (separate
Postgres, separate containers, separate VPS or separate project on Railway/Hetzner).
Client data never co-tenants. This is both a security posture and a sales point.

---

## 2. Tech Stack

| Layer | Choice | Version | Why |
|---|---|---|---|
| API framework | **Python 3.12 + FastAPI** | v1 | Async ingestion, Pydantic validation, the LLM ecosystem lives in Python |
| LLM access | **LiteLLM SDK** (library, not proxy) | v1 | Provider-agnostic: Claude / GPT / others behind one interface; per-client model config |
| Extraction | **Structured outputs (JSON schema)** | v1 | Schema-enforced extraction; cheap model (Haiku / 4o-mini) for classification, stronger model for complex documents |
| Doc parsing | **PyMuPDF** (PDF), **python-docx** (DOCX) | v1 | Resumes and legal docs are half the value; pure-Python, fast |
| Email in | **Gmail API** | v1 | The recruiting flagship source |
| Email in | **Microsoft Graph** (Outlook) | v2 | Non-negotiable for Western law/insurance clients — built when first O365 client lands |
| WhatsApp in | **WhatsApp Business API** via Twilio (global) / Gupshup (India) | v2 | Official API only — compliance is a selling point; built when India outreach starts |
| Forms in | **Generic webhook endpoint** | v1 | Catches Typeform, Webflow, WordPress, anything |
| Destinations | **Google Sheets** + **generic outbound webhook** | v1 | Covers most SMBs; webhook covers the rest via Zapier/Make |
| Destinations | **HubSpot** | v2 | Built when first HubSpot client lands; Salesforce only when a client pays |
| DB | **PostgreSQL 16** | v1 | Leads, extractions, audit trail, conversation state |
| Queue/scheduler | **Celery + Redis** | v2 | Follow-up sequences, retries, dead-letter handling — sold as feature, built on first demand |
| Review UI | **FastAPI + HTMX** (or Next.js later) | v1 | One page: low-confidence queue, approve/correct; corrections logged as tuning data |
| Deploy | **Docker Compose per client** | v1 | Isolation, clean billing, simple ops |
| Config | **One YAML per client** (the "pack") | v1 | New client = new file, no code changes |

---

## 3. The Config Pack (the product inside the product)

Each client is fully described by one file. Example — recruiting pack:

```yaml
client: acme-staffing
sources:
  - type: gmail
    address: jobs@acmestaffing.com
    filter: "has:attachment"
  - type: webhook
    path: /hooks/acme-careers-form

extraction_schema:
  name: { type: string, required: true }
  email: { type: string, required: true }
  phone: { type: string }
  current_role: { type: string }
  years_experience: { type: number }
  skills: { type: array, items: string }
  expected_salary: { type: string }

qualification:
  rules:
    - if: "years_experience >= 5 and 'java' in skills"
      tag: HOT
    - if: "years_experience >= 2"
      tag: WARM
    - default: COLD

confidence_threshold: 0.85   # below this → review queue

destinations:
  - type: google_sheets
    sheet_id: "1AbC..."
    tab: "Candidates"
  - type: webhook
    url: "https://hooks.acme.com/ats-intake"

follow_up:
  - delay_hours: 24
    channel: email
    template: "ack_and_next_steps"
  - delay_hours: 72
    channel: email
    template: "interview_slots"
    stop_on_reply: true

notifications:
  slack_webhook: "https://hooks.slack.com/..."
  notify_on: [HOT, review_queue]
```

---

## 4. API Endpoints

All endpoints under `/api/v1`. Internal auth via API key header (`X-API-Key`).

### Ingestion
```
POST  /ingest/webhook/{source_id}     Generic inbound webhook (forms, custom)
POST  /ingest/whatsapp                WhatsApp Business API webhook receiver
POST  /ingest/email/notify           Gmail/Graph push notification receiver
POST  /ingest/manual                  Manual upload (file or raw text) for testing
```

### Leads
```
GET   /leads                          List leads (filter: tag, status, date, source)
GET   /leads/{id}                     Full lead: extraction, confidence, audit trail
PATCH /leads/{id}                     Update fields / re-tag manually
POST  /leads/{id}/requeue             Re-run extraction (e.g. after config change)
```

### Review Queue
```
GET   /review                         Pending low-confidence extractions
POST  /review/{id}/approve            Approve as-is → routes to destination
POST  /review/{id}/correct            Submit corrected fields → routes + logs correction
POST  /review/{id}/reject             Discard (spam/irrelevant), logged
```

### Follow-ups
```
GET   /followups                      Scheduled + sent follow-ups per lead
POST  /followups/{id}/cancel          Cancel a scheduled follow-up
POST  /leads/{id}/followups/trigger   Manually trigger next sequence step
```

### Config & Ops
```
GET   /config                         Current client pack (sanitized, no secrets)
POST  /config/validate                Dry-run validate a pack YAML before applying
GET   /stats                          Volume, tag breakdown, avg confidence,
                                      review-queue rate, response latency, LLM cost
GET   /audit/{lead_id}                Full replayable trail for one lead
GET   /health                         Liveness + dependency checks
```

### Response shape (lead)
```json
{
  "id": "ld_8f3a",
  "source": "gmail:jobs@acmestaffing.com",
  "received_at": "2026-06-13T09:14:02Z",
  "extraction": {
    "name": "Priya Sharma",
    "email": "priya@example.com",
    "years_experience": 6,
    "skills": ["java", "spring boot", "aws"]
  },
  "confidence": 0.93,
  "tag": "HOT",
  "status": "routed",
  "destinations": [
    { "type": "google_sheets", "status": "success", "at": "2026-06-13T09:14:09Z" }
  ],
  "followups": [
    { "step": 1, "channel": "email", "scheduled_at": "2026-06-14T09:14:09Z" }
  ],
  "llm_cost_usd": 0.0007,
  "latency_ms": 6400
}
```

---

## 5. Data Model (core tables)

```
clients          id, name, pack_version, created_at
leads            id, client_id, source, raw_payload_ref, received_at, status
extractions      id, lead_id, schema_version, fields(jsonb), confidence,
                 model, prompt_tokens, completion_tokens, cost_usd, latency_ms
qualifications   id, lead_id, tag, rule_matched, evaluated_at
routings         id, lead_id, destination, status, response_ref, attempted_at
followups        id, lead_id, step, channel, template, scheduled_at,
                 sent_at, stopped_reason
review_items     id, lead_id, reason, resolved_by, resolution,
                 corrected_fields(jsonb), resolved_at
audit_log        id, lead_id, event, detail(jsonb), at      -- append-only
```

The `corrected_fields` history is the long-term moat: per-client correction data
shows exactly where extraction fails, which tunes prompts/schemas per vertical.

---

## 6. Key Design Decisions

1. **Schema-enforced extraction, never free-form.** The LLM fills a JSON schema or
   the result is rejected. No "the AI wrote something weird in the CRM" incidents.
2. **Confidence gate before any destination write.** Below threshold → review queue.
   Wrong data in a law firm's CRM is worse than no data.
3. **Append-only audit log.** Every event for every lead, replayable. Sells itself
   to legal/health; saves us in every "what happened to this lead?" support ticket.
4. **Idempotent ingestion.** Message-ID / hash dedupe — email retries and webhook
   double-fires must not create duplicate leads.
5. **Stop-on-reply for follow-ups.** A human replied = sequence halts. Automation
   that ignores replies destroys the client's reputation and ours.
6. **Cheap-model-first routing.** Classification and simple extraction on Haiku /
   4o-mini; escalate to a stronger model only when schema validation fails or the
   document is complex. Keeps per-lead cost ~$0.001 vs $0.01+.
7. **Per-client isolation over multi-tenancy.** Slightly more ops, dramatically
   simpler security story, zero noisy-neighbor risk, clean per-client billing.

---

## 7. Versioned Build Plan

**Scope rule:** v1 contains ONLY what the 60-second demo video needs.
Everything else ships when a client pays for it or outreach requires it.

### v1 — The Demo Ships (2 weeks, recruiting pack only)

**In scope:**
- Sources: `POST /ingest/manual` + **Gmail** only
- Parsing: PDF (PyMuPDF) + DOCX (python-docx)
- LLM extraction, schema-enforced, with confidence score
- Qualification rules engine → HOT/WARM/COLD
- Destinations: **Google Sheets** + generic outbound webhook only
- Review queue (bare HTMX page: approve / correct / reject)
- Append-only audit log + `/stats` with LLM cost tracking
- Docker Compose deploy, running on Latent Labs' own inbox (customer zero)
- The 60-second flagship demo recorded

**Explicitly cut from v1:**
- Follow-up scheduler (Celery + Redis) — biggest cut, saves 3–4 days.
  Sold as a feature, built for the first client who wants it.
- WhatsApp connector, Outlook/Graph, HubSpot

**Day-by-day:**

| Day | Build | Done when |
|---|---|---|
| 1 (Sat) | FastAPI skeleton, YAML pack loader, parser, LLM extraction, Postgres write | Resume PDF on `/ingest/manual` → structured lead row with confidence |
| 2 (Sun) | Qualification rules engine + Google Sheets connector | PDF in → tagged row in a real Sheet |
| 3–4 | Gmail API watch + pull, idempotent dedupe | Real email with resume → Sheet row, untouched |
| 5–6 | Review queue (HTMX): approve / correct / reject, corrections logged | Low-confidence resume lands in queue; correction routes it |
| 7 | Audit endpoints + `/stats` (volume, tags, confidence, LLM cost) | Stats reflect every lead processed |
| 8–9 | Generic outbound webhook destination; error handling, retries, edge cases (corrupt PDFs, empty docs, non-resume attachments) | Garbage in → graceful handling, nothing crashes |
| 10 | Docker Compose, `.env.example`, deploy runbook | `docker compose up` on a fresh VPS works |
| 11 | Customer zero: deploy on Latent Labs inbox | Our own inquiries flowing through it live |
| 12 | Record 60-second demo, README polish, GitHub cleanup | Demo link ready for Upwork proposals + LinkedIn featured section |
| 13–14 | Buffer (something WILL slip) + first Upwork proposals out | 5 proposals sent with demo link |

### v2 — First Clients Need It (built on demand, ~1 week each)

- **Follow-up scheduler** — Celery + Redis, sequences, stop-on-reply, retries.
  Trigger: first client asks for follow-ups (most will).
- **WhatsApp Business API connector** (Twilio sandbox → production) + real estate
  pack. Trigger: India outreach begins (GTM Phase 1).
- **Outlook / Microsoft Graph source.** Trigger: first Western client on Office 365
  (expect this immediately — law firms and insurance live on Outlook).
- **HubSpot destination.** Trigger: first client whose CRM is HubSpot.

### v3 — Scale Signals (only after 5+ paying clients)

- Salesforce connector (when a client pays for it)
- Clinic + legal + coaching packs (driven by which vertical converts best)
- Multi-language extraction (Hindi/regional for India volume)
- Self-serve onboarding UI (agency-configured until 10+ clients prove the model)
- Per-client tuning from `corrected_fields` history

### Never (scope discipline)

- Voice / call intake
- Fine-tuned models (prompt + schema iteration is enough at this volume)
- Unofficial WhatsApp APIs
