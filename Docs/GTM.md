# IntakeOS — Go-To-Market Plan

*Latent Labs internal. Who we sell to, how we reach them, what we charge.*

---

## 1. Market Reality (validated June 2026)

The pain, in customers' own words (from top AI consultancy profiles serving this
market): "1,000 emails a day across 28 mailboxes with no system to triage them.
Intake workflows that lose leads because nobody followed up fast enough. Manual
data entry that slows down billing, quoting, reporting." Across insurance agencies,
law firms, healthcare practices, accounting firms, contractors, MSPs, staffing
companies.

What the market pays (2026 benchmarks):

| Engagement | Western pricing |
|---|---|
| Single-flow automation build (lead intake → CRM → outreach) | $3,000–$15,000 |
| Mid-market integrated system | $20,000–$100,000 |
| Custom workflow automation for a mid-size firm | $10,000–$50,000 one-time |
| Monitoring/maintenance retainer | $500–$5,000/mo (mid-market: $2,000–$8,000/mo) |
| Real case: LLM doc-classification workflow, 60-person firm | $14,000 project + $900/mo; payback 4.9 months |

Key takeaway: **the same engine sells for $3K to a 10-person firm and $25K+ to a
200-person firm.** Deal size scales with company size, not build effort. Outreach
should therefore climb up-market as fast as proof allows.

Threat noted: Meta's free WhatsApp Business AI (India, May 2026) answers FAQs.
It does not extract to custom schemas, qualify against business rules, push to
CRMs, or maintain audit trails. We sell the pipe between inbox and system of
record — not a chatbot.

---

## 2. Target Segments (three tiers, climb upward)

### Tier 1 — SMB service firms (5–50 staff) — proof + cash flow
- Recruiting/staffing agencies, real estate brokerages, clinics, coaching firms
- Deal size: $3K–$8K setup + $500–$1,500/mo
- Decision maker: founder/owner — decides alone, decides fast
- Purpose: first 5 clients, testimonials, case studies with hard numbers

### Tier 2 — Mid-market service firms (50–500 staff) — the real money
- Insurance agencies, law firms, staffing firms with branch offices, property
  management groups, healthcare networks
- Deal size: $15K–$50K projects + $2K–$8K/mo retainers
- Decision maker: COO / Head of Operations / Managing Partner — needs ROI math,
  references, and the audit-trail/compliance story (which we have)
- Purpose: this is where the agency revenue actually lives. One Tier 2 client
  = ten Tier 1 clients in revenue.

### Tier 3 — India + SEA volume
- Real estate, clinics, coaching institutes drowning in WhatsApp leads
  (30–100/day from Click-to-WhatsApp ads)
- Deal size: ₹40K–₹2L setup + ₹8K–₹20K/mo
- Purpose: volume, local references, content material, recurring base

### Pricing ladder

| Tier | Setup | Retainer |
|---|---|---|
| Tier 1 (one pack, 1–2 sources, 1 destination) | $3,000–$5,000 | $500–$1,500/mo |
| Tier 1 custom (multi-source, custom rules) | $6,000–$12,000 | $1,000–$2,000/mo |
| Tier 2 (multi-department, compliance, integrations) | $15,000–$50,000 | $2,000–$8,000/mo |
| India/SEA | ₹40,000–₹2,00,000 | ₹8,000–₹20,000/mo |

Revenue math: 5 Tier 1 retainers ≈ $2.5K–$7.5K/mo. One Tier 2 win changes the
year. Both run on the same engine.

---

## 3. Revenue Channels — Ranked by Money

### Channel 1: Direct outbound (cold email + LinkedIn) — PRIMARY
This is where the business comes from. Tier 1 and Tier 2 clients do not browse
Upwork — they get reached, or they never hear of us. 80% of sales effort goes here.

### Channel 2: Inbound content (LinkedIn + X + YouTube/IG) — COMPOUNDING
Latent Labs channels shift from generic AI news to build-in-public + vertical
demos. Content doesn't close deals directly — it makes cold outreach warmer
(prospects check the profile before replying) and generates inbound over months.

### Channel 3: Upwork — SMALL, immediate cash + proof
A handful of fixed-price wins for testimonials and cash flow. Saved searches:
"email parsing", "lead intake", "resume parsing", "CRM automation", "intake
workflow". Proposal formula: demo link in line one — "this is built; your project
is a configuration of it, delivered in days at fixed price." Do not let Upwork
bidding consume outreach time. Cap: 5 proposals/week.

---

## 4. Plan of Attack (phases)

### Phase 0 — Build + ammunition (weeks 1–2)
- Engine v1 ships (scope per SPEC.md versioned plan), recruiting pack first
- Deployed on Latent Labs' own inquiry inbox — **we are customer zero**; every
  pitch starts with "this runs on our business right now"
- The flagship 60-second demo recorded: resume email arrives → 8 seconds →
  structured row with HOT tag; low-confidence one lands in review queue
- Outreach infrastructure set up in parallel (see 5.1) so Phase 1 starts with
  zero delay: outreach domain warming, prospect lists built, profiles repositioned

### Phase 1 — First clients (weeks 3–6)
- Outbound machine runs at full cadence (see Section 5): cold email to Tier 2,
  LinkedIn to Tier 1, Upwork capped at 5/week
- Target: 2–3 paying clients. Testimonials > revenue at this stage. Discount in
  exchange for a written case study with hard numbers (hours saved, response
  time before/after).

### Phase 2 — Case studies + climb up-market (weeks 6–10)
- One written case study per client; anonymized if required
- Cold email sequences updated to lead with the case study numbers
- Tier 2 outreach intensifies — ops leaders respond to peer proof, not demos
- Content engine publishing weekly; every vertical pack becomes a short video
- Target: 5+ total clients, at least one Tier 2 conversation in pipeline

### Phase 3 — Retainer base + productize learnings (months 3–6)
- 10+ retainers = stable agency base
- The pack that converts best gets doubled down on (likely recruiting or real
  estate); a landing page per winning vertical
- Referral loop: every happy client asked for 2 introductions; partner channel
  (marketing agencies running lead-gen ads) activated with revenue share

---

## 5. The Outreach Playbook (the core of this plan)

Split of labor: one founder owns the engine and technical demos; the other owns
list-building, sending, and follow-ups. Replies above a technical threshold get
handed to the technical founder. Both review pipeline weekly.

### 5.1 Infrastructure first (set up during build weeks — non-negotiable)

- **Separate outreach domain** (e.g. latentlabs.io if main is .com) — protects
  the main domain's email reputation. 2–3 mailboxes on it.
- **Domain warm-up for 2–3 weeks** via a warm-up tool before any real sending.
  Cold email from a cold domain = spam folder = channel dead on arrival.
- **List building:** Apollo.io (or similar) for Tier 2 — filter by industry
  (staffing, insurance, legal, property management), headcount 50–500, titles
  COO / VP Ops / Head of Operations / Managing Partner, geography US/UK/AU.
  LinkedIn Sales Navigator for Tier 1 founders.
- **Sending tool:** Instantly / Smartlead for sequenced cold email with
  auto-stop-on-reply. Volume discipline: max 30–40 emails/mailbox/day.
- **Company LinkedIn page + both founders' profiles repositioned:** headline
  states the outcome ("AI intake automation for service businesses — inbox to
  CRM in seconds"), featured section pins the 60-second demo. The profile is
  the landing page; prospects check it before replying.
- **CRM for ourselves:** every prospect, touch, and reply tracked (a Sheet is
  fine at first — or IntakeOS itself, which is also the demo).

### 5.2 Cold email — the Tier 2 weapon (and Tier 1 at scale)

Cold email reaches mid-market ops leaders that LinkedIn won't. This is the
channel for the big money.

Weekly cadence: 150–200 new prospects entered into sequence (within tool
volume limits), 3-touch sequence, every reply answered same day.

**Touch 1 (the problem, their numbers):**
> Subject: intake at {Company}
>
> {FirstName} — when a lead or referral emails {Company}, someone on your team
> reads it, retypes it into {CRM if known / "your CRM"}, and decides if it's
> worth chasing. At your volume that's likely 15–25 staff-hours a week.
>
> We built a system that does it automatically — reads the email/attachment,
> extracts the details, scores the lead, pushes it to the CRM in seconds.
> Anything it's unsure about goes to a human review queue, so nothing wrong
> ever lands in your system.
>
> Worth a 60-second video of it working?

**Touch 2 (+3 days — the proof):**
> One firm was spending 18 minutes per inbound brief across three reviewers
> (~360 hours/year). Automating the triage paid for itself in under 5 months.
>
> Here's the 60-sec demo: {link}. It's live on our own inbox right now.

**Touch 3 (+4 days — the breakup):**
> {FirstName} — closing the loop. If intake volume at {Company} is under
> 20 items/day, the math probably doesn't justify it and I'll stop here.
> If it's more than that, 15 minutes is all I need to show you the numbers.
> Either way, all the best with the busy season.

Rules: plain text, no images, no links in touch 1 (deliverability), personalize
the first line per prospect (their hiring page, a review, a press mention —
30 seconds of research), never automate replies.

### 5.3 LinkedIn — the Tier 1 channel + warm layer for Tier 2

LinkedIn closes founders directly and warms the same Tier 2 people being cold
emailed (they see the connection request + content after the email).

Weekly cadence: 40–60 connection requests, 20 quality message conversations.

- **Connection request:** no pitch. One true line about them ("Saw {Company} is
  opening the Manchester office — congrats"). Blank requests convert worse;
  pitchy ones get ignored.
- **Message 1 (after accept, value-first):** "Quick question — when a lead
  emails or messages your team, who types it into the CRM? Asking because we
  built a tool that does it automatically with qualification logic, and
  {vertical} firms are seeing ~20 hrs/week back. Happy to send a 60-sec video —
  no pitch."
- **Message 2 (+3 days):** the demo video. "Live system, not a mockup — running
  on our own inbox right now."
- **Message 3 (+5 days):** the ROI/case framing, ask for 15 minutes.

Content cadence (makes all outreach warmer): 2 posts/week from the company
page and founders — one build-in-public (an architecture decision, a review-queue
story), one outcome post ("recruiter went from 4-hour to 40-second lead
response"). Outcome posts attract buyers; build posts attract referrers.

### 5.4 X/Twitter — indie + startup layer

Build-in-public threads on IntakeOS (architecture decisions, demo GIFs, client
wins). The 8-second demo GIF is the unit of content — pin it. Weekly: search and
reply genuinely under founder posts complaining about lead handling, CRM data
entry, missed follow-ups. DM only after a public interaction, same value-first
structure. This channel sells Tier 1 and builds the referral network.

### 5.5 India / SEA — WhatsApp-first, in-person advantage

- Positioning flips: lead with WhatsApp (it's where the leads are), email second
- Bangalore: founder meetups, broker associations, clinic chains — the demo is
  done live on a phone: WhatsApp lead → CRM row in seconds. In-person demo
  closes faster than any deck here.
- Partner channel: digital marketing agencies running Click-to-WhatsApp ads —
  their ads create the lead flood, we handle the flood. Revenue share per
  referral. One agency partner = recurring deal flow.
- Pricing in ₹, lower setup / higher retainer to match local cash-flow norms

### 5.6 Weekly operating rhythm (once Phase 1 starts)

| Activity | Volume | Owner |
|---|---|---|
| New cold email prospects sequenced | 150–200 | Outreach founder |
| LinkedIn connection requests | 40–60 | Outreach founder |
| LinkedIn conversations advanced | 20 | Outreach founder |
| Upwork proposals (cap) | 5 | Technical founder |
| Content posts (LinkedIn + X) | 2–3 | Split |
| Demo calls | as booked | Technical founder |
| Pipeline review | 1 | Both |

---

## 6. Positioning Lines (use everywhere, keep consistent)

- **One-liner:** "IntakeOS turns inbox chaos into CRM records — in seconds,
  not hours."
- **Recruiting:** "Every resume in your inbox becomes a structured candidate
  record before your coffee gets cold."
- **Real estate:** "Reply to every lead in under a minute. Even at 2am. Even
  when 100 came in today."
- **ROI frame (Western):** "Your team loses 15–25 hours a week to intake triage.
  This pays for itself in the first month."
- **Compliance frame (Tier 2 legal/insurance/health):** "Confidence-scored
  extraction, human review queue, append-only audit trail. Nothing wrong ever
  lands in your system — and you can prove what happened to every lead."
- **Anti-positioning:** Not a chatbot. Not Zapier. The AI layer between your
  inbox and your system of record.

---

## 7. Honest Numbers — What's Verified vs Assumed

Keep this section. Re-read it whenever the plan feels like it's working on paper.

**Verified (multiple independent 2026 sources):**
- Pricing bands in Section 1–2 (builds $3K–$15K, retainers $500–$5K/mo,
  mid-market $20K–$100K). Assume real closes land lower-middle of each band.
- The $14K + $900/mo case study (4.9-month payback) is a real published case.
- Meta's free WhatsApp Business AI in India (May 2026) is real.

**Sourced but biased — use carefully:**
- "15–25 hrs/week lost to intake" comes from freelancer sales pitches, not
  studies. Never quote it as fact — ask the prospect THEIR numbers instead
  (items/day, who handles them, minutes each). Their own math closes deals;
  our borrowed stat doesn't.
- "30–100 WhatsApp leads/day" comes from vendors selling WhatsApp tools.

**Assumptions (ours, unproven):**
- Outreach cadences and templates are standard practice, not tested by us.
  Expect cold email reply rates of 1–5%, mostly "not now."
- Phase 1 "2–3 clients in weeks 3–6" is a stretch goal, not a benchmark.
  Realistic sequence: Upwork + Tier 1 founders close first (they buy on demo);
  Tier 2 only opens after at least one written case study with hard numbers.
  A no-name agency cold-emailing US COOs gets silence until there's proof.
- ₹ pricing is estimated from market norms, not scraped data. Adjust after
  the first three Indian conversations.

**The rule:** every number in this doc gets replaced by OUR number as soon as
we have one (real reply rates, real close rates, real deal sizes). The plan is
a starting hypothesis, not a forecast.

---

## 8. What We Don't Do (scope discipline)

- No outbound spam tooling for clients (reputation risk, different market)
- No generic "AI consulting" — one engine, configured
- No unofficial WhatsApp APIs — official Business API only
- No per-seat SaaS pricing yet — agency model first; productize after 10+
  clients prove which pack wins
- Upwork never exceeds 20% of sales effort — the business is outbound
