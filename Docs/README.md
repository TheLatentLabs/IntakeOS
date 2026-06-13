# IntakeOS

**AI intake engine for service businesses — from inbox chaos to structured CRM records in seconds.**

---

## The Problem

Service businesses everywhere — law firms, clinics, recruiters, real estate brokers, insurance agencies, coaching institutes — receive their leads and work requests as unstructured messages: emails, WhatsApp chats, web form submissions, attached PDFs and resumes.

Today, a human reads each one, figures out what it is, retypes the details into a CRM or spreadsheet, decides if the lead is worth pursuing, and — usually too late or never — follows up.

The cost:

- **15–25 hours per week** lost to manual triage and data entry
- **Leads lost to slow response** — the first business to reply usually wins the deal
- **No follow-up discipline** — cold leads stay cold because nobody has time to chase them
- **It gets worse with growth** — more leads means more drowning, not more revenue

## What IntakeOS Does

IntakeOS sits between a business's inboxes and its systems of record.

```
WhatsApp / Email / Web Forms / Attachments
              │
              ▼
   ┌─────────────────────┐
   │      IntakeOS       │
   │  read → extract →   │
   │  qualify → route    │
   └─────────────────────┘
              │
              ▼
   CRM / Google Sheets / ATS
   + automated follow-ups
   + human review queue for edge cases
```

For every inbound message and attachment, IntakeOS:

1. **Reads** it — email body, WhatsApp message, form payload, PDF/DOCX attachment
2. **Extracts** structured data against a per-client schema (name, budget, location, skills, urgency — whatever that business needs)
3. **Qualifies** it against the client's own rules (HOT / WARM / COLD, or custom rubric)
4. **Pushes** a clean record into their CRM, Google Sheet, or ATS — within seconds
5. **Follows up** automatically on the client's sequence (24h, 72h, custom)
6. **Escalates** anything uncertain to a human review queue with a confidence score

## Why It's Different

- **Confidence scoring + human review queue.** Low-confidence extractions go to a human, not into the CRM. Production-grade trust, not demo-grade guessing.
- **Config packs, not rebuilds.** Each client is a configuration file — extraction schema, qualification rules, destination, follow-up sequence. New vertical = new pack, same engine.
- **Isolated deployment per client.** Each client runs their own stack. Their data never shares a database with anyone else's. Legal and healthcare clients require this; everyone else appreciates it.
- **Full audit trail.** Every extraction is logged: what came in, what the AI extracted, at what confidence, what was pushed where. Replayable, reviewable, defensible.

## Vertical Packs (launch set)

| Pack | Intake | Extracts | Pushes To |
|---|---|---|---|
| **Recruiting** | Resumes via email | Name, contact, skills, experience, current role | ATS / Sheet |
| **Real Estate** | WhatsApp leads from ads | Budget, location, property type, timeline | CRM + follow-up sequence |
| **Clinics** | Appointment requests | Symptoms, preferred time, patient details | Booking sheet + confirmation |
| **Legal** | Inquiry emails + documents | Case type, urgency, jurisdiction, conflict check fields | CRM + review queue |
| **Coaching/EdTech** | Course inquiries | Course interest, budget, timeline | Sheet + brochure follow-up |

## Quickstart

```bash
git clone <repo>
cp .env.example .env        # add API keys
cp packs/recruiting.yaml config/client.yaml   # pick a vertical pack
docker compose up
```

See [SPEC.md](./SPEC.md) for architecture and API reference.
See [GTM.md](./GTM.md) for the business plan and market strategy.

---

*Built by Latent Labs.*
