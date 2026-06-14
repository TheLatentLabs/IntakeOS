# IntakeOS — Engine (v1 slice)

AI intake engine: inbound message → structured, confidence-scored, qualified lead.
See [`Docs/README.md`](./Docs/README.md) for the product story and
[`Docs/SPEC.md`](./Docs/SPEC.md) for the full architecture.

This repo currently implements the **Day-1 v1 slice**: text/file in on
`/ingest/manual` → structured lead row with confidence, qualification tag, and
an append-only audit trail. It runs **with zero API keys** via a deterministic
fallback extractor (lean by design); add a small model to use real LLM extraction.

## What's built

```
inbound text/file
      │
      ▼  parse (txt/pdf/docx)
      ▼  extract  → JSON-schema-enforced fields + confidence   (small model OR fallback)
      ▼  confidence gate  ── below threshold ──▶ status: review (human queue)
      ▼  qualify (rules engine) → HOT/WARM/COLD
      ▼  route → status: routed
   every step appended to the lead's audit log
```

| Module | Role |
|---|---|
| `app/config.py` | Loads the per-client YAML **pack** (schema, rules, threshold) |
| `app/parsing.py` | txt / PDF (PyMuPDF) / DOCX (python-docx) → text |
| `app/matchers.py` | Generic, vertical-agnostic fallback matchers (email/phone/number/keywords/title) |
| `app/extraction.py` | Schema-enforced extraction; small-model-first via LiteLLM, schema-driven fallback |
| `app/qualification.py` | Safe rules engine (simpleeval) → tag |
| `app/pipeline.py` | The deterministic spine + confidence gate + audit |
| `app/store.py` | In-memory leads + append-only audit log |
| `app/main.py` | FastAPI endpoints |

### One generic engine, many verticals

The code contains **no domain knowledge**. A business is described entirely by a
pack in `packs/`. Two ship as examples — `recruiting.yaml` (resumes → candidates)
and `real_estate.yaml` (buyer leads → qualified prospects). Same engine, swap the
pack:

```powershell
$env:INTAKEOS_PACK = "packs/real_estate.yaml"   # then run/serve as usual
```

Each field may declare an optional no-LLM `match` hint (`email`, `phone`,
`number`, `keywords`, `title_line`) so the offline fallback works for any
vertical; with an LLM configured, it fills every field regardless.

## Run

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000/docs for interactive API docs.

Quick offline check (no server):

```powershell
.\.venv\Scripts\python.exe scripts\smoke.py
```

## Tests

```powershell
.\.venv\Scripts\python.exe -m pytest
```

65 tests cover pack loading, parsing (txt/docx), generic matchers, fallback
extraction + scoring, the qualification rules engine, the full pipeline
(gate / routing / audit), idempotent ingestion, the review-queue flow
(approve / correct / reject), `/stats`, the HTTP API (incl. LLM-error graceful
fallback), replay-smoke cases, and a second vertical (real estate) proving the
engine is domain-agnostic.

See [`Docs/TESTING.md`](./Docs/TESTING.md) for the lightweight production
testing flow, including the k6 load test.

## Endpoints

| Method | Path | Purpose |
|---|---|---|
| GET | `/health` | Status, active pack, extractor in use |
| POST | `/api/v1/ingest/manual` | Ingest via form field `text` or uploaded `file` |
| POST | `/api/v1/ingest/manual/json` | Ingest via JSON `{ "text": "...", "source": "..." }` |
| GET | `/api/v1/leads?tag=&status=` | List leads (filterable) |
| GET | `/api/v1/leads/{id}` | One lead with full audit trail |
| GET | `/api/v1/review` | Leads held for human review |
| POST | `/api/v1/review/{id}/approve` | Approve as-is → qualify + route |
| POST | `/api/v1/review/{id}/correct` | Apply corrected fields → route (correction logged) |
| POST | `/api/v1/review/{id}/reject` | Discard (spam/irrelevant), logged |
| GET | `/api/v1/stats` | Volume, status/tag breakdown, avg confidence, review rate |

Ingestion is **idempotent**: the same `(source, content)` won't create a
duplicate lead (email retries / webhook double-fires are safe).

## Use a real small model (optional)

Copy `.env.example` to `.env` and set, e.g.:

```
INTAKEOS_MODEL=anthropic/claude-3-5-haiku-latest
ANTHROPIC_API_KEY=sk-...
```

LiteLLM routes to whichever provider the model string names. No key set = the
deterministic fallback runs and everything still works (just lower confidence).

## Not yet built (per SPEC versioned plan)

Gmail source, review-queue UI, Google Sheets/webhook destinations, follow-up
scheduler, Postgres, Docker Compose. Those are the next v1 days / v2 features.
