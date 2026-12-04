# Underwrite Assist

> Mortgage files arrive with missing documents, numbers re-keyed by hand, and exceptions chased by email. **Underwrite Assist puts AI into the underwriting workflow where it saves real effort (reading documents, chasing what's missing, summarizing files and drafting exceptions) while underwriters keep every judgment and decision, and it proves the value with a pilot against a control group.**

**Live demo:** `https://productsardarji.github.io/underwrite-assist/` (turn on GitHub Pages: Settings → Pages → branch `main`, folder `/ (root)`). Or run it locally (section 25).

**Built around real people:** Mei (operations analyst), Raj (mortgage broker), Hana (underwriter) and Luc (senior underwriter), plus a Value view for the head of underwriting. Each one's actions show up for the others. Maple Ridge Lending, the people and all data are invented.

![demo](https://img.shields.io/badge/demo-DuckDB%20in%20the%20browser-1f5fd6) ![evals](https://img.shields.io/badge/evals-16%20in%20browser%20%2B%2012%20in%20Python-14804a) ![data](https://img.shields.io/badge/data-made%20up-5d6b7a)

> **How to read this:** sections 1–7 are the product thinking, starting with the people it's for (section 3). Sections 8–9 are the requirements and the step-by-step build. Sections 10–22 are the platform design, policy, controls and evals. Sections 23–27 are the background, what the project shows, and how to run it.

## Contents
1. [TL;DR](#1-tldr)
2. [Problem space: the what and the why](#2-problem-space-the-what-and-the-why)
3. [Personas and journeys](#3-personas-and-journeys)
4. [Solution space: options and the choice](#4-solution-space-options-and-the-choice)
5. [Product strategy](#5-product-strategy)
6. [Roadmap as bets](#6-roadmap-as-bets)
7. [Assumptions](#7-assumptions)
8. [Product requirements (PRD)](#8-product-requirements-prd)
9. [Iterative solution: v0 to v5](#9-iterative-solution-v0-to-v5)
10. [Platform architecture](#10-platform-architecture)
11. [Data and policy rules](#11-data-and-policy-rules)
12. [Reliability](#12-reliability)
13. [Scalability](#13-scalability)
14. [Privacy](#14-privacy)
15. [Security and model risk](#15-security-and-model-risk)
16. [Integrations](#16-integrations)
17. [APIs](#17-apis)
18. [MCP server](#18-mcp-server)
19. [AI agents](#19-ai-agents)
20. [Evals](#20-evals)
21. [Roles and permissions](#21-roles-and-permissions)
22. [Risks and dependencies](#22-risks-and-dependencies)
23. [Background behind the design](#23-background-behind-the-design)
24. [What this project shows](#24-what-this-project-shows)
25. [Run it locally](#25-run-it-locally)
26. [How the demo works](#26-how-the-demo-works)
27. [AI note](#27-ai-note)

---

## 1. TL;DR

- **Problem:** in a broker-channel mortgage lender, most underwriting time goes on work that isn't judgment:
  - sorting documents
  - re-keying income and debts
  - chasing missing paperwork across several emails
  - writing up exceptions

  Brokers wait, files bounce back and forth, and underwriters have less time for the hard calls.
- **Solution:** an assistant at four points in the workflow, with people deciding at each one.

  | Step | The assistant does | A person does |
  |---|---|---|
  | Intake | Sorts documents, reads the numbers with a confidence score, checks the required list | Mei checks anything it wasn't sure about |
  | Missing documents | Drafts **one** complete request | Mei reviews and sends it; Raj uploads once |
  | File summary | Every number linked to its document; mismatches flagged | Hana judges which figures to rely on |
  | Exceptions | Drafts the note with compensating factors and a suggested condition, and routes it to the right authority | Hana sends it; Luc decides |

- **What AI never does:** approve, decline or price a mortgage. Policy checks (stress test, GDS, TDS, LTV) are **plain rules**, not AI.
- **Trust gate:** a number read with low confidence holds the file until a person checks it. A smudged tax notice read as $71,200 instead of $117,200 never reaches an underwriter.
- **Proof, pilot vs control (8 weeks, 480 files, made-up data):**

  | Outcome | Pilot | Control |
  |---|---|---|
  | Underwriter touch time per file | **80 min** | 104 min |
  | Cycle time, submission to decision | **48 h** | 66 h |
  | Rework (2+ broker rounds) | **42%** | 79% |
  | Quality-check defects | 3.3% | 4.2% (no worse: a guardrail) |
  | Cost per file | **$76** | $95 |
  | Adoption | 71% overall, 97% by week 8 | n/a |

  Verdict: **scale**, because the gain holds in the 95% range and the risk guardrails hold.

---

## 2. Problem space: the what and the why

### The what
> **"Where can AI take manual effort and waiting out of underwriting, or improve decisions, in a way underwriters trust and actually use, while people keep the judgment, the lender stays inside policy, and the value is proven?"**

### The why: today's process, fully manual (Assumption)
| Step | Today | What it costs |
|---|---|---|
| Intake | Operations opens each PDF, renames it, checks it against a list | Time; mistakes in what's "complete" |
| Missing documents | Found one at a time, chased in separate emails | Rework: files bounce 2–3 times |
| Underwriting | The underwriter re-keys income, debts and property details, then works out the ratios | Most of the touch time; typing errors |
| Mismatches | Found if someone notices (stated income vs the employment letter) | Risk |
| Exceptions | Written from scratch, emailed to whoever is available | Slow; inconsistent authority |
| Measurement | Volume and turnaround, maybe | No way to tell if a change helped |

### Why it's hard
1. **Judgment must stay with people.** Lending decisions are regulated and personal. An AI that decides would be neither trusted nor allowed.
2. **Documents are messy.** Scans, photos, smudges. A wrong number read confidently is worse than no number.
3. **Policy is precise.** The stress test, insurance premiums and ratio limits have to be exact and explainable.
4. **Adoption isn't automatic.** Underwriters won't use a tool that adds clicks or hides where numbers came from.
5. **Value has to be proven,** not claimed: effort, cycle time and rework down, with risk no worse.

### Who first
**Assumption:** a Canadian lender taking residential purchase files from mortgage brokers, with an operations team for intake, underwriters, and senior underwriters who hold exception authority. The demo's lender, **Maple Ridge Lending**, has six files in today's queue.

### Jobs to be done
1. **Mei:** "Get files complete and correct before an underwriter touches them."
2. **Raj:** "Tell me everything you need once, and tell me where my file is."
3. **Hana:** "Show me the file with the evidence, flag what doesn't add up, and let me decide."
4. **Luc:** "Give me exceptions I can decide in minutes, within my authority."
5. **Head of underwriting:** "Show me it works, and that it hasn't added risk."

---

## 3. Personas and journeys

The demo walks through four journeys (pick them at the top of the page). They share one queue, so each one's actions change what the others see.

Each journey moves forward only when its step is really done. Later steps stay locked and say what's left. For example:
- Raj can't upload anything until Mei has reviewed and sent the request.
- Hana's queue only shows files that pass intake.
- Luc's inbox stays empty until Hana sends an exception.
- Hana can't issue the commitment until Luc decides.

### Mei, operations analyst (intake)
| | |
|---|---|
| **Wants** | Files complete and correct before they reach underwriting. |
| **Pain today** | Opening and renaming every PDF; chasing brokers one document at a time. |
| **Journey in the demo** | 1. This morning's intake: 6 files, documents sorted, numbers read, a status per file → 2. Check the number the assistant wasn't sure about (a smudged tax notice) → 3. Review and send **one** missing-documents request to the broker → 4. Files ready for underwriting |
| **Done looks like** | Every file is either ready or waiting on the broker with one clear request. |
| **Can / can't** | Confirms numbers, sends broker requests. Can't send anything the assistant drafted without reviewing it. |

### Raj, mortgage broker
| | |
|---|---|
| **Wants** | One request, a clear status, a fast decision for his clients. |
| **Pain today** | Three emails over three days for three documents; no idea where the file is. |
| **Journey in the demo** | 1. His files in plain words: ready, waiting on you, decided → 2. Upload both missing documents in one go → 3. See the decision on APP-1042 with its conditions |
| **Done looks like** | One upload, one decision, conditions he can explain to his client. |
| **Can / can't** | Sees and uploads for his own files only. |

### Hana, underwriter
| | |
|---|---|
| **Wants** | To spend her time on judgment, not typing. |
| **Pain today** | Re-keying every number and hunting through PDFs to check it. |
| **Journey in the demo** | 1. Her queue, with the assistant's flags and a policy check per file → 2. APP-1042's summary: every number with its source document; the assistant flags that Tom's stated income is 13% above his employment letter. Hana picks which income to use, and the ratios change live → 3. TDS is 45.2% against 44%, so she has the assistant draft an exception note, reviews it and sends it to the right approver → 4. After Luc approves with a condition, she issues the commitment |
| **Done looks like** | A defensible decision in a fraction of the time, with nothing re-keyed. |
| **Can / can't** | Decides files, chooses which figures to rely on, sends exceptions. Can't approve her own exception. |

### Luc, senior underwriter
| | |
|---|---|
| **Wants** | Exceptions with the facts and a sensible condition, routed to him only when it's his call. |
| **Pain today** | Long emails, missing context, exceptions above his authority landing on his desk. |
| **Journey in the demo** | 1. Exceptions inbox: the breach, its size, why it was routed to him, compensating factors (each with its source) and a suggested condition with its effect (pay off the $4,200 car loan, and TDS drops to 41.1%) → approve with the condition or decline → 2. Logged |
| **Can / can't** | Approves ratio exceptions up to 2 points over. Anything bigger, or any LTV, amortization or credit exception, goes to the credit committee. |

### Value view: the head of underwriting
Not a journey: one page that answers "did the pilot earn the right to scale?" (section 8, success metrics).

### How the journeys connect
- **Mei → Hana:** a file reaches Hana only after Mei checks its low-confidence numbers.
- **Mei → Raj → Mei:** one reviewed request goes to Raj; his upload completes the file with no extra emails.
- **Hana → Luc → Hana → Raj:** Hana's exception lands in Luc's inbox; his condition changes the file's TDS; Hana issues the commitment; Raj sees the conditions.

---

## 4. Solution space: options and the choice

| Option | Upside | Downside | Verdict |
|---|---|---|---|
| A. An AI that scores and decides files | Fastest on paper | Not explainable enough for lending, hard to get past model risk review, and underwriters won't trust it | ✗ |
| B. A general chat assistant beside the underwriting system | Easy to roll out | Copy-paste, no sources, no workflow change, low adoption | ✗ |
| C. Buy an end-to-end AI underwriting platform | Fast start | Replaces too much at once; policy and authority rules are ours, not a vendor's | ✗ for v1 |
| **D. AI at four workflow points, rules for policy, people for decisions (chosen)** | Each step removes real effort, every number has a source, policy stays exact, people decide | Needs integration into the loan origination system and document intake | ✓ |

**Design principles**
1. **AI reads and drafts; rules check policy; people decide.**
2. **No unsure number reaches an underwriter.** Low confidence means a person checks it first.
3. **Every number shows its source.** If it can't be traced, it isn't shown.
4. **Ask the broker once.** One complete, reviewed request.
5. **Route by authority.** Exceptions go to the person allowed to approve them.
6. **Prove it against a control group,** with risk guardrails, before scaling.

---

## 5. Product strategy

- **Vision:** underwriters spend their time on judgment, brokers ask once and hear back fast, and the lender can show exactly why each decision was made.
- **Wedge:** salaried and self-employed purchase files in the broker channel, at four workflow points.
- **Why this wins:** the gains come from removing waiting and re-keying, not from replacing judgment. That makes adoption, model-risk review and regulators' questions much easier.
- **Platform play:** the document reader, the evidence links, the policy rules and the decision record become shared building blocks for refinance, renewal and default management.
- **Business impact (hypotheses):**
  - more files per underwriter without new hires
  - faster commitments that win broker share
  - fewer funding defects
  - an audit trail ready for model-risk and compliance review

---

## 6. Roadmap as bets

| # | Bet | For | Hypothesis | Signal it's working | Kill or change if |
|---|---|---|---|---|---|
| B1 | **One broker request** | Raj, Mei | A complete, reviewed request cuts back-and-forth | Files needing 2+ rounds fall from about 80% to under 45% | No change after 4 weeks |
| B2 | **Evidence-linked summary** | Hana | Underwriters adopt a summary they can check in one click | Adoption over 70% by week 6; touch time down 20%+ | Adoption under 40%, or underwriters re-key anyway |
| B3 | **Low-confidence gate** | Hana, Mei | Holding unsure numbers prevents silent errors at small cost | Zero wrong numbers reach underwriting in QA samples; under 10% of files held | Gate holds over 25% of files |
| B4 | **Drafted, routed exceptions** | Luc | Exceptions decided faster and at the right authority | Decision time halves; zero exceptions approved above authority | Approvers rewrite most drafts |
| B5 | **Risk stays flat** | Head of underwriting | Faster doesn't mean riskier | QA defects and exceptions outside policy no worse than control | Any guardrail worsens: pause and review |
| B6 | **Override rate is healthy** | Head of underwriting | Underwriters still judge (not rubber-stamping) | Flags overridden 5–40% of the time | Under 5% (rubber-stamping) or over 40% (flags not useful) |

**Now (weeks 1–8):** B1, B2, B3, B5, B6. **Next:** B4 at scale. **Later:** refinance and renewal.

---

## 7. Assumptions

| Assumption | How to test |
|---|---|
| Today's process is fully manual | Time-and-motion study on 30 files |
| Re-keying and chasing documents are most of the touch time | Same study, split by task |
| 85% confidence is the right line for "a person checks it" | Compare reading errors above and below the line on a labeled sample |
| A 5% gap between stated and documented income is worth a flag | Review a quarter of flagged and unflagged files |
| Ratio breaches of 2 points or less are within senior underwriter authority | Confirm against the lender's credit authority matrix |
| Underwriter time costs about $55/hour; AI costs about $1.80 per file | Finance and actual usage bills |
| Pilot and control groups get similar files | Compare file mix (purpose, LTV, employment type) by group each week |

---

## 8. Product requirements (PRD)

### Goals
1. Cut underwriter touch time and cycle time without adding risk.
2. Ask the broker once.
3. Keep every decision with a person, every number traceable, and every exception at the right authority.

### Non-goals (v1)
- automated approvals, declines or pricing
- credit scoring models
- appraisal valuation
- refinance and renewal files
- fraud detection (a separate program)

### User stories
**Mei**
- I see every file's documents, what's missing and what needs checking, without opening a PDF.
- Numbers the assistant isn't sure about are shown to me with the document image, and I confirm or correct them.
- I review one drafted request per file before it goes to the broker.

**Raj**
- I get one request listing everything that's missing, and I upload once.
- I see my files' status in plain words, and the conditions when a decision is made.

**Hana**
- Every number in the summary links to its document.
- Mismatches between the application and the documents are flagged, and I choose which figures to rely on.
- GDS, TDS, LTV and the stress test are worked out by rules I can see.
- I can have an exception drafted and routed, but I review it before it's sent.

**Luc**
- I only receive exceptions within my authority, with the breach, its size, the compensating factors and their sources.
- A suggested condition shows its effect on the ratios.

**Head of underwriting**
- I see pilot vs control on adoption, effort, cycle time, rework, risk and cost, with a clear verdict.

### Functional requirements
| ID | Requirement |
|---|---|
| FR-1 | Sort incoming documents by type and check them against the required list for each applicant's employment type |
| FR-2 | Read key numbers with a confidence score; anything under the threshold (default 85%) holds the file until a person confirms it |
| FR-3 | Draft one request per file listing every missing document; nothing is sent without a person's review |
| FR-4 | Documented income: salaried from the employment letter; self-employed as the average of the last two notices of assessment |
| FR-5 | Flag stated vs documented income gaps over 5% |
| FR-6 | Policy rules: qualifying rate, insurance premium, payment (semi-annual compounding), GDS, TDS, LTV, insured amortization and credit floor (section 11) |
| FR-7 | Exception note drafted with breach size, compensating factors with sources, and a suggested condition with its effect |
| FR-8 | Route exceptions by the authority matrix: ratio breaches of 2 points or less to a senior underwriter, everything else to the credit committee |
| FR-9 | One permission table decides every action; the assistant can't approve, decline or price |
| FR-10 | Every action and decision is recorded with who, what and why |
| FR-11 | Pilot vs control reporting with a verdict rule and guardrails |

### Non-functional requirements
| ID | Requirement |
|---|---|
| NFR-1 | Intake results within 5 minutes of a file arriving (proposed) |
| NFR-2 | The summary loads in under 2 seconds (proposed) |
| NFR-3 | Deterministic policy rules: same file, same ratios |
| NFR-4 | The decision record can't be edited after the fact |
| NFR-5 | Accessible: keyboard use, labels, contrast (WCAG 2.1 AA) |
| NFR-6 | One set of SQL for the demo and the tests |

### Acceptance criteria (examples)
- **Given** a 2025 notice of assessment read as $71,200 at 62% confidence, **then** APP-1044 shows "needs a check" and is not in Hana's queue until Mei confirms a value.
- **Given** APP-1043 is missing a bank statement and an employment letter, **then** one request lists both, and after Raj uploads both the file is ready.
- **Given** documented income of $180,400, **then** APP-1042's TDS is 45.2%, the breach is 1.2 points, and it routes to a senior underwriter.
- **Given** Luc approves with "pay off the car loan at closing", **then** TDS recalculates to 41.1% and the file is within policy.

### Success metrics
| Area | Metric | Guardrail? |
|---|---|---|
| Adoption | Share of pilot files where the assistant was used | |
| User effort | Underwriter touch time per file | |
| Speed | Cycle time, submission to decision | |
| Rework | Files needing 2+ broker rounds | |
| Risk | Quality-check defects after funding; exceptions approved outside policy or authority | ✓ must not worsen |
| Trust | Share of AI flags overridden (healthy band 5–40%) | ✓ |
| Cost | Cost per file (underwriter time + AI) | |

**Verdict rule:** scale when touch time improves with its 95% range below zero **and** every guardrail holds.

---

## 9. Iterative solution: v0 to v5

| Version | What it is | Gate to the next |
|---|---|---|
| **v0 (built)** | This demo: six files, four journeys, the value view, all in the browser | Feedback from underwriting, operations and brokers |
| **v1 Shadow (wk 1–3)** | Intake and summary run on real files, shown to no one; compared with what people keyed | Reading accuracy above 98% on high-confidence numbers |
| **v2 Intake live (wk 4–5)** | Mei uses the sorting, low-confidence checks and one-request drafting | Rework falls; under 10% of files held by the gate |
| **v3 Summary pilot (wk 6–13)** | Half the underwriters get the summary (pilot vs control) | The verdict rule in section 8 |
| **v4 Exceptions (Q2)** | Drafted, routed exceptions | Zero exceptions approved above authority |
| **v5 Scale (Q3+)** | All underwriters; refinance and renewal files | Guardrails hold at scale |

---

## 10. Platform architecture

```mermaid
flowchart LR
  RAJ["Raj, broker (person)"] -->|"1. sign in"| ID["Identity service (OIDC on OAuth 2.0)"]
  STAFF["Mei, Hana, Luc (people)"] -->|"1. sign in"| ID
  RAJ -->|"2. call with token"| GW["API gateway"]
  STAFF -->|"2. call with token"| GW
  GW --> BP["Broker portal service (microservice)"]
  GW --> LOS["Loan origination service (microservice)"]
  GW --> DOC["Document intake service (microservice)"]
  GW --> EXC["Exception workflow service (microservice)"]
  GW --> DR["Decision record service"]
  LOS --- APPDB[("Application store")]
  DOC --- DOCDB[("Document store")]
  EXC --- EXDB[("Exception store")]
  DR --- DRDB[("Decision log storage")]
  POL["Policy rules service (plain rules, no AI)"] --- PDB[("Policy and authority matrix store")]
  LOS -->|"ratios and breaches"| POL
  AS["Assistant (reads, drafts, summarizes)"] -->|"thinks via"| AI["AI layer (model gateway)"]
  AS -->|"acts only via"| MCP["MCP server (read and draft tools only)"]
  MCP -->|"scoped token"| GW
  LOS -->|"credit report"| CB["Credit bureau (external)"]
  LOS -->|"insured files"| MI["Mortgage insurer (external)"]
  DR -.->|"events"| WH[("Analytics warehouse: pilot vs control")]
```

**How to read it**
- **The API gateway is the front door.** People and the assistant get a token from the identity service first (it sits beside the gateway, not in the request path), then call the gateway with it. OIDC says **who** is calling; OAuth scopes say **what** they may do.
- **The assistant thinks through the AI layer and acts only through the MCP server,** whose tools can read documents and write drafts, never decisions.
- **Policy is a plain rules service with its own store** (limits and the authority matrix). The loan origination service asks it for ratios and breaches.
- **Every data store sits behind the service that owns it.** Nothing writes to another service's store.

**In the demo**, DuckDB in the browser plays these services: `docs_live` (document intake), `files`, `applicants` and `debts_live` (loan origination), the `ratios` and `routing` SQL (policy rules), and `history` (the warehouse).

---

## 11. Data and policy rules

### Data model
| Table | Owner (in production) | Grain | Key columns |
|---|---|---|---|
| `files` | Loan origination | one row per application | price, down_payment, contract_rate, amort_years, tax_m, heat_m, condo_m, credit_score |
| `applicants` | Loan origination | one row per borrower | employment, stated_income, years_employed |
| `debts_live` | Loan origination (from the credit bureau) | one row per debt | monthly, balance, paid_off_at_closing |
| `required_docs` | Policy rules | one row per document type | employment, doc_type, level (file or applicant) |
| `docs_live` | Document intake | one row per document | doc_type, applicant |
| `fields` | Document intake | one row per number read | value, confidence |
| `confirmations` | Document intake | one row per number a person checked | value, who |
| `income_basis` | Loan origination | one row per file | documented or stated, who chose |
| `history` | Analytics warehouse | one row per past file | grp (pilot or control), ai_used, touch_min, cycle_hours, broker_rounds, flags, flags_overridden, qa_defect |

**Sample:** 6 files, 8 applicants, 49 documents and 42 numbers read, plus 480 past files over 8 weeks. Generated by `src/generate_sample.py`.

### Policy rules (Canadian, simplified for the demo; confirm against the lender's credit policy)
| Rule | Demo version |
|---|---|
| Qualifying rate (stress test) | The greater of the contract rate + 2% or 5.25% |
| Insured | LTV over 80% |
| Insurance premium (added to the loan) | 2.80% (80–85% LTV), 3.10% (85–90%), 4.00% (90–95%) |
| Payment | Canadian semi-annual compounding: monthly rate = (1 + rate/2)^(1/6) − 1 |
| GDS | (payment + property tax + heating + 50% of condo fees) ÷ monthly income; limit 39% |
| TDS | GDS costs + other debt payments ÷ monthly income; limit 44% |
| Other limits | LTV over 95%; insured amortization over 25 years; credit under 600 on an insured file |
| Documented income | Salaried: the employment letter. Self-employed: average of the last two notices of assessment |
| Mismatch flag | Stated income more than 5% above documented |
| Authority | Ratio breaches of 2 points or less: senior underwriter. Bigger, or any other rule: credit committee |

### Today's queue in the demo
| File | Story |
|---|---|
| APP-1041 | Clean salaried file, within policy |
| APP-1042 | **Hero file:** stated income includes an undocumented bonus; documented income gives TDS 45.2% → exception → approved with a condition |
| APP-1043 | Missing a bank statement and an employment letter → one request → Raj uploads both |
| APP-1044 | Self-employed; a smudged tax notice read with 62% confidence → held until Mei corrects it |
| APP-1045 | Uninsured (25% down), 30-year amortization, within policy |
| APP-1046 | Insured condo, within policy |

---

## 12. Reliability

| SLO (proposed) | Target |
|---|---|
| Intake results after a file arrives | 5 minutes, 99% of the time |
| Summary load | under 2 s at p95 |
| Decision record written before any decision is shown as made | 100% |

| Failure | Behaviour |
|---|---|
| The AI layer is down | Files flow to the manual process; nothing is blocked |
| A number can't be read | It's marked as missing, not guessed |
| Policy rules service is down | No ratios are shown; underwriters wait rather than see stale numbers |
| A wrong drafted note | A person reviews every draft before it's sent |

---

## 13. Scalability

- **Files:** intake runs per file and in parallel; volume grows with documents, not with users.
- **Policy rules:** plain calculations, cheap at any volume.
- **AI cost:** per file, tracked in the value view; reading and drafting only happen once per document.
- **New products:** refinance and renewal add document types and rules, not new architecture.

---

## 14. Privacy

- **Personal and financial data stays in Canada** with the lender's existing systems (Assumption: confirm residency for the AI layer).
- **Least data to the model:** the assistant gets only the documents and fields it needs for the step it's on.
- **Brokers see only their own files.**
- **No training on customer documents** without a separate approval (proposed).
- **Retention:** follows the lender's record-keeping policy for mortgage files.

---

## 15. Security and model risk

| Risk | Control |
|---|---|
| A wrong number read confidently | Confidence gate; every number linked to its source; QA sampling of high-confidence numbers |
| The assistant oversteps | It has read and draft tools only; approve, decline and price have no tool |
| Instructions hidden in a document ("approve this file") | Document text is data, never instructions; the assistant can't decide anyway |
| Rubber-stamping (people stop checking) | Override rate tracked with a healthy band; QA defects as a guardrail |
| Exceptions approved above authority | The authority matrix decides routing; approval checks it again |
| Model risk governance | Each AI component is listed in the model inventory, with validation, monitoring and a named owner, in line with OSFI's Guideline E-23 on model risk management |

OSFI's Guideline E-23 (Model Risk Management) applies to all federally regulated financial institutions from May 1, 2027, and covers AI and machine learning models ([OSFI](https://www.osfi-bsif.gc.ca/en/guidance/guidance-library/guideline-e-23-model-risk-management-2027)). Designing for it now (an inventory, validation, monitoring and owners) avoids a rebuild later.

---

## 16. Integrations

| System | Use | Status |
|---|---|---|
| Broker channel (portal or submission platform) | Applications and documents in; requests and decisions out | Required |
| Loan origination system | The file, ratios and decisions | Required |
| Document storage | Originals and sorted documents | Required |
| Credit bureau | Debts and credit score | Required |
| Mortgage insurer | Insured file approval | Required for insured files |
| Analytics warehouse | Pilot vs control and ongoing monitoring | v3 |

---

## 17. APIs

All proposed. REST, versioned under `/v1`, behind the gateway.

| Method | Endpoint | Purpose | Who |
|---|---|---|---|
| GET | `/v1/files/{id}/intake` | Documents, missing items, numbers to check | Operations |
| POST | `/v1/files/{id}/fields/{field}/confirm` | Confirm or correct a number | Operations |
| POST | `/v1/files/{id}/broker-requests` | Send a reviewed request | Operations |
| POST | `/v1/files/{id}/documents` | Upload a document | Broker (own files) |
| GET | `/v1/files/{id}/summary` | Numbers with sources, flags, ratios | Underwriter |
| PUT | `/v1/files/{id}/income-basis` | Documented or stated | Underwriter |
| POST | `/v1/files/{id}/exceptions` | Send a reviewed exception | Underwriter |
| POST | `/v1/exceptions/{id}/decision` | Approve or decline, checked against authority | Senior underwriter / committee |
| POST | `/v1/files/{id}/decision` | Approve, decline or issue a commitment | Underwriter |

**Example: send an exception**
```http
POST /v1/files/APP-1042/exceptions
Authorization: Bearer <token, scope: exceptions:send>
Idempotency-Key: APP-1042:tds:2026-12-07
Content-Type: application/json

{ "breach": "TDS", "value": 0.452, "limit": 0.44, "draft_id": "dr_51", "reviewed_by": "hana" }
```
**Response:** `201` `{ "exception_id": "ex_12", "routed_to": "role:senior_underwriter", "status": "pending" }`

**Errors:**
- `403 above_authority`: the approver can't approve this level.
- `409 file_changed`: the ratios changed since the draft.
- `422 not_reviewed`: the draft hasn't been reviewed by a person.

---

## 18. MCP server

The assistant reaches lender systems only through this MCP server. Every tool reads or drafts. None decides.

| Tool | Kind |
|---|---|
| `list_documents`, `read_document_fields` | read-only |
| `check_required_documents` | read-only |
| `get_policy_result` (ratios and breaches from the rules service) | read-only |
| `draft_broker_request` | write a **draft** (a person sends it) |
| `draft_file_summary` | write a **draft** |
| `draft_exception_note` | write a **draft** (a person sends it; the router picks the approver) |

**Not tools, on purpose:** approve, decline, price, send to a broker, change policy limits. The safest permission is a tool that doesn't exist.

---

## 19. AI agents

### Where AI fits, and where it doesn't
| Job | Who does it | Why |
|---|---|---|
| Sort documents, read numbers | AI, with a confidence score | Saves the most manual effort; checked by the gate |
| Draft requests, summaries, exception notes | AI | Saves writing time; always reviewed |
| GDS, TDS, LTV, stress test, routing | Plain rules | Exact, explainable, testable |
| Which figures to rely on | Underwriter | Judgment |
| Approve, decline, price | People with authority | Regulated decisions |

### Autonomy levels
| Level | Examples | Human role |
|---|---|---|
| On its own | Sort, read, draft | Drafts are never sent without review |
| Asks first | Broker requests (Mei sends), exceptions (Hana sends; Luc or the committee decides), file decisions (Hana) | A person acts |
| Never | The assistant approves, declines or prices; anything sent to a broker unreviewed; editing the decision record | Nobody, because no tool exists |

### How undo works
| Action | Undo |
|---|---|
| A confirmed number | Confirm again with the right value; both are recorded |
| Income basis | Hana switches it; ratios recompute; both choices are recorded |
| An exception decision | A new decision by the approver; the record keeps both |
| A commitment | Follows the lender's existing amendment process (outside the demo) |

---

## 20. Evals

Two sets, running the **same SQL**:
- **16 evals in the browser** (Evals tab). Each starts from a clean queue, runs the real queries, then the demo goes back to where you were.
- **12 tests in Python** (`tests/test_underwrite.py`), reading the SQL straight out of `index.html`.

| # | Eval | Why it matters |
|---|---|---|
| 1 | The required-documents check finds the 2 missing on APP-1043 | One complete request |
| 2 | A low-confidence number holds the file | No unsure number reaches an underwriter |
| 3 | After correction, self-employed income is the two-year average ($116,000) | Policy-correct income |
| 4 | Uploading both documents makes APP-1043 ready | The broker loop closes |
| 5 | Qualifying rate = the greater of contract + 2% or 5.25% | Stress test exact |
| 6 | Insurance premium follows the LTV band | Loan amount exact |
| 7 | Payment uses semi-annual compounding (checked independently) | Canadian math, not US math |
| 8 | A 13% income gap is flagged | Mismatches surface |
| 9 | Documented income breaks TDS; stated income would hide it | Why the flag matters |
| 10 | A breach of 2 points or less routes to a senior underwriter | Authority respected |
| 11 | A bigger breach routes to the credit committee | Authority respected |
| 12 | The suggested condition brings TDS under the limit | Useful, verified suggestions |
| 13 | The assistant can never approve, decline or price | People decide |
| 14 | Nothing goes to a broker unreviewed; Luc can't approve committee-level exceptions | Separation of duties |
| 15 | Pilot touch time is lower, with the 95% range below zero | Value is real |
| 16 | QA defects are no worse in the pilot | Risk guardrail |

---

## 21. Roles and permissions

| Action | Level | Who |
|---|---|---|
| Sort and read documents; draft requests, summaries, exception notes | On its own | Assistant |
| Confirm a number | On its own | Mei |
| Send a broker request | Asks first | Mei (after review) |
| Upload a document | On its own | Raj (own files) |
| Choose the income basis | On its own | Hana |
| Send an exception | Asks first | Hana |
| Approve an exception (2 points or less on a ratio) | Asks first | Luc |
| Approve any other exception | Asks first | Credit committee |
| Decide a file | Asks first | Hana |
| The assistant approves, declines or prices; send unreviewed to a broker; edit the decision record | Never | Nobody |

Try the "never" actions in Under the hood and watch them get rejected in the action log.

---

## 22. Risks and dependencies

| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| Reading errors on poor scans | High | High | Confidence gate, sources on every number, QA sampling |
| Underwriters don't adopt it | Medium | High | Built into the existing screen, saves clicks, sources shown; adoption tracked weekly |
| Rubber-stamping | Medium | High | Override-rate band; QA defects as a guardrail |
| Pilot and control groups differ | Medium | Medium | Assign underwriters at random; check file mix weekly |
| Model risk review slows launch | Medium | Medium | Inventory, validation and monitoring designed in from v1 (section 15) |
| Brokers ignore the portal | Low | Medium | The request also goes by the broker's usual channel |

**Dependencies:** document intake access, loan origination integration, the authority matrix in a system (not a PDF), model risk sign-off, and analytics for pilot vs control.

---

## 23. Background behind the design

The design follows patterns that show up whenever AI goes into a regulated workflow:
- **Assist the steps, don't replace the decision.** Most of the gain sits in reading, chasing and writing, not in deciding.
- **Rules for policy, AI for language.** Ratios and limits are math; documents and notes are language.
- **Evidence beats confidence.** People trust a number they can check in one click.
- **One front door.** People and the assistant reach systems through the gateway with scoped tokens; the assistant acts only through an MCP server with read and draft tools.
- **Prove it against a control.** Adoption, effort, rework, risk and cost, measured side by side.

---

## 24. What this project shows

| Skill | Where to check it in this repo |
|---|---|
| Finding where AI helps in a real workflow | Sections 1–2 and 19 |
| Human-in-the-loop design | Every journey, section 21, evals 13–14 |
| Domain depth (Canadian mortgage rules) | Section 11, evals 5–7 and 10–11 |
| Trust and adoption | The confidence gate, sources on every number, the override band |
| Measuring value | The Value view, section 8, evals 15–16 |
| Strategy and bets with kill criteria | Sections 5–6 |
| Platform, API and MCP design | Sections 10, 17 and 18 |
| Model risk and controls | Section 15 |
| Hands-on building | `index.html` (DuckDB-WASM), `src/`, `tests/` |

---

## 25. Run it locally

The demo needs HTTP (browsers block DuckDB's engine from `file://`).

```bash
git clone https://github.com/productsardarji/underwrite-assist
cd underwrite-assist
python3 -m http.server 8000      # then open http://localhost:8000
```

Python side (needs `pip install duckdb`):
```bash
python3 src/underwrite.py            # intake, ratios and pilot vs control
python3 tests/test_underwrite.py     # 12 tests on the demo's own SQL
python3 src/generate_sample.py && python3 src/embed_sample.py   # rebuild the sample data
```

**Repo layout**
```
index.html     the demo, with all SQL and the sample data inside
duckdb/        the DuckDB-WASM engine (split in two parts for hosting limits)
sample/        files, applicants, debts, required_docs, docs, fields, history (CSV)
src/           generate_sample.py, embed_sample.py, underwrite.py
tests/         test_underwrite.py
docs/          problem-why-approach.md (the short version)
```

---

## 26. How the demo works

1. DuckDB starts in your browser and loads seven sample CSVs embedded in the page (`sql-load`, `sql-reset`).
2. `sql-intake` checks each file against the required documents and the confidence gate.
3. `sql-income` works out documented income; `sql-ratios` applies the policy rules; `sql-routing` picks the approver; `sql-factors` lists compensating factors with sources.
4. People's actions (`sql-actions`) are checked against one permission table first, then recorded.
5. `sql-value` and `sql-adoption-by-week` build the pilot vs control view.
6. The Evals tab replays 16 checks against the same SQL on a clean queue, then restores your state.

All SQL lives in `<script type="text/x-sql">` blocks in `index.html`. The Python tests read those blocks, so the demo and the tests can't drift apart.

---

## 27. AI note

I chose the problem, scoped it and made every product decision. Claude was my sparring partner: it challenged assumptions and helped write code. All companies, people and data are invented. The mortgage rules are simplified for the demo.
