# IntakeOS Testing

This repo currently uses a lean testing setup: fast Python tests for correctness
and one k6 script for API load. Bigger dataset/eval tooling is intentionally
deferred until we have real or anonymized client leads.

## 1. Correctness Tests

Run the full test suite:

```powershell
.\.venv\Scripts\python.exe -m pytest
```

These tests cover:

- pack loading and schema validation
- generic fallback matchers
- parsing text/DOCX attachments
- extraction, confidence scoring, and LLM-error fallback
- HOT/WARM/COLD qualification
- confidence gate, routing, audit log, review queue
- idempotent ingestion
- API endpoints
- small replay-smoke cases across recruiting and real estate

## 2. Replay Smoke Tests

The replay smoke test is deliberately tiny:

```powershell
.\.venv\Scripts\python.exe -m pytest tests\test_replay_smoke.py
```

It uses a few inline lead examples to prove the most important behavior:

- clear recruiting leads route as HOT/WARM
- weak recruiting leads go to review
- clear real-estate leads route as HOT
- weak real-estate leads go to review
- swapping packs does not leak config between tests

This is not a golden dataset yet. When we have real or synthetic lead examples
worth preserving, promote them into a proper dataset format.

## 3. k6 Load Test

Start the API in one terminal:

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Then run the k6 script in another terminal:

```powershell
k6 run load\k6\intake_ingest.js
```

Optional custom base URL:

```powershell
$env:BASE_URL = "http://127.0.0.1:8000"
k6 run load\k6\intake_ingest.js
```

The script checks:

- every request returns HTTP 200
- every response has a lead id
- the generated lead routes successfully
- the generated lead is tagged HOT
- failure rate stays below 1%
- p95 latency stays below 750 ms

Do not use `--reload` for serious performance testing. For local smoke testing,
it is fine.

## Deferred For Later

Do not add these until there is a real need:

- large `evals/golden_leads/` dataset
- Hugging Face/Kaggle importers
- DeepEval or Promptfoo prompt regression tests
- Langfuse/Braintrust production LLM tracing
- Locust scenario tests

The next sensible upgrade is a small golden dataset built from anonymized real
leads or carefully designed synthetic leads for the first target vertical.
