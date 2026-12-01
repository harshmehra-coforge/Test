# Technical System Design (TSD)
## Property & Casualty (P&C) Insurance Web Application

### Version: 1.0
### Date: 2026-12-01
### Author: Solution Architect Agent

---

## 1. Introduction & Problem Statement

This document provides the Technical System Design for a self-contained Property & Casualty (P&C) Insurance web application supporting Quote generation, Policy Administration, and First Notice of Loss (FNOL) claims, as defined in the associated BRD.

The solution demonstrates **industry-aligned quoting, policy issuance, coverage validation, and FNOL intake** for Personal Auto and Homeowners lines of business, supporting:
- Instant premium quoting (no manual underwriting, synchronous response)
- Enforced business-rule validation at each workflow stage
- Guaranteed data and flow traceability (all actions persistently audited)
- A modern, single-page, HTML/JS frontend experience

**Technology stack:** Python 3.11+, FastAPI, SQLite (local), and a pure HTML/JavaScript client, as per the explicit user mandate. No authentication or external dependencies.

---

## 2. Scope

### In Scope
- Quote, Policy, and Claim (FNOL) lifecycles, including all P&C business rules from the BRD
- All data captured, validated, and persisted locally in SQLite
- Single-page, browser-based UI (HTML/JS)
- API-driven architecture (FastAPI schemas)
- Pure Python/SQLite backend (no ORMs, no external libraries)
- End-to-end traceability: requirements → design → implementation → test

### Out of Scope
- Authentication/authorization (user explicitly excluded)
- Any integration with third-party or external systems (e.g., payments, address checks)
- Payment, billing, or premium collection modules
- Regulatory/regional extensions, multi-line-of-business, and commercial P&C processes
- Policy endorsement, mid-term adjustment, renewal, cancellation, or claims adjudication (intake only)
- Advanced fraud detection, underwriting scoring, or complex rating engines (documented as future enhancement)

---

## 3. References
- Business Requirements Document (BRD) v1.0, 2026-12-01
- User Request (SDLC workflow)
- Property & Casualty Insurance domain knowledge (see BRD references)

---

## 4. Architecture Overview

### 4.1 Solution Architecture

This system is organized around three main business modules (Quote, Policy, FNOL Claim), each exposed via a RESTful API in FastAPI, with a shared SQLite database for persistence and a single-page HTML/JavaScript frontend consuming those APIs.

- **Backend:** Python 3.11+, FastAPI, SQLite (file mode, local disk)
- **Frontend:** Single-page HTML + JavaScript (no framework)
- **API Layer:** FastAPI endpoints for all user workflows and data CRUD
- **No authentication layer**: all actions are available to the single implied user
- **No external calls or dependencies**: all logic/data is self-contained

### 4.2 System Context and Dataflow
- All requests originate from the browser client, interacting with FastAPI over HTTP/S.
- Each API request triggers business-rule validation (parameter, logical, referential integrity).
- All persistent entities (Quote, Policy, Claim) are modeled as SQLite tables, enforcing foreign key constraints.
- The database is bundled with the application (in-file, local storage).
- The system does not scale beyond single-user, demo reference use due to architectural constraints (see Known Limitations).

### 4.3 Key Design Decisions
- Use of SQLite was chosen for ease of local, zero-install, non-production operation; all referential integrity is enforced at the DB level.
- FastAPI provides async HTTP APIs, automatic validation via Pydantic schemas, and OpenAPI docs for local/in-browser consumption.
- All business rules and life-cycle state transitions are enforced in backend service logic; frontend is a thin, client-only UI.
- All user actions are synchronous, with immediate result/validation (see NFRs).

---

## 5. Data Model and Persistence

### 5.1 Entity Relationship Summary

The following entities formalize the application's data model (see BRD §7, §8):
- **Quote**: Stores quote rating data, coverage selection, and calculated premium. Key fields: quote_id (PK), line_of_business, applicant_name, risk attributes, coverage_limits, deductible, premium, status, created_at.
- **Policy**: Issues from a Quote, captures coverage and term. Key fields: policy_id (PK), policy_number, quote_id (FK), named_insured, coverage/deductible/premium, effective/expiration dates, status.
- **Claim**: FNOL intake, linked to Policy. Key fields: claim_id (PK), claim_number, policy_id (FK), loss details, claimant info, status, submitted_at.

All relationships are enforced by SQLite foreign keys: Policy → Quote (1:N), Claim → Policy (1:N).

### 5.2 Data Dictionary (by entity)

#### Quote
- `quote_id` (INTEGER, PK, autoincrement)
- `line_of_business` (TEXT, 'Auto' or 'Home')
- `applicant_name` (TEXT)
- `risk_attributes` (TEXT, JSON-serialized per line LOB schema)
- `coverage_limits` (TEXT)
- `deductible` (INTEGER)
- `premium` (REAL)
- `status` (TEXT: 'Draft', 'Converted')
- `created_at` (DATETIME)

#### Policy
- `policy_id` (INTEGER, PK, autoincrement)
- `policy_number` (TEXT, unique)
- `quote_id` (INTEGER, FK → Quote)
- `line_of_business` (TEXT)
- `named_insured` (TEXT)
- `coverage_limits` (TEXT)
- `deductible` (INTEGER)
- `premium` (REAL)
- `effective_date` (DATE)
- `expiration_date` (DATE)
- `status` (TEXT: 'Active')

#### Claim
- `claim_id` (INTEGER, PK, autoincrement)
- `claim_number` (TEXT, unique)
- `policy_id` (INTEGER, FK → Policy)
- `date_of_loss` (DATE)
- `loss_location` (TEXT)
- `loss_description` (TEXT)
- `claimant_name` (TEXT)
- `claimant_contact` (TEXT)
- `status` (TEXT: 'Submitted')
- `submitted_at` (DATETIME)

### 5.3 SQLite DDL

```sql
CREATE TABLE IF NOT EXISTS quotes (
    quote_id INTEGER PRIMARY KEY AUTOINCREMENT,
    line_of_business TEXT NOT NULL,
    applicant_name TEXT NOT NULL,
    risk_attributes TEXT NOT NULL,
    coverage_limits TEXT NOT NULL,
    deductible INTEGER NOT NULL,
    premium REAL NOT NULL,
    status TEXT NOT NULL,
    created_at DATETIME NOT NULL
);

CREATE TABLE IF NOT EXISTS policies (
    policy_id INTEGER PRIMARY KEY AUTOINCREMENT,
    policy_number TEXT NOT NULL UNIQUE,
    quote_id INTEGER NOT NULL,
    line_of_business TEXT NOT NULL,
    named_insured TEXT NOT NULL,
    coverage_limits TEXT NOT NULL,
    deductible INTEGER NOT NULL,
    premium REAL NOT NULL,
    effective_date DATE NOT NULL,
    expiration_date DATE NOT NULL,
    status TEXT NOT NULL,
    FOREIGN KEY (quote_id) REFERENCES quotes (quote_id)
);

CREATE TABLE IF NOT EXISTS claims (
    claim_id INTEGER PRIMARY KEY AUTOINCREMENT,
    claim_number TEXT NOT NULL UNIQUE,
    policy_id INTEGER NOT NULL,
    date_of_loss DATE NOT NULL,
    loss_location TEXT NOT NULL,
    loss_description TEXT NOT NULL,
    claimant_name TEXT NOT NULL,
    claimant_contact TEXT NOT NULL,
    status TEXT NOT NULL,
    submitted_at DATETIME NOT NULL,
    FOREIGN KEY (policy_id) REFERENCES policies (policy_id)
);
```

## 6. Solution Architecture Diagram

The following illustrates the end-to-end architecture.

```mermaid
flowchart TB
    subgraph frontend["Frontend: index.html + JS (SPA)"]
      user["User<br/>Browser"]
    end

    subgraph api["FastAPI Backend"]
      quoteapi["Quote Service (POST/GET /quotes)"]
      policyapi["Policy Service (POST/GET /policies)"]
      claimapi["Claim/FNOL Service (POST/GET /claims)"]
    end

    db[("SQLite DB (quotes, policies, claims)")]

    user -- "HTTP/JSON" --> quoteapi
    user -- "HTTP/JSON" --> policyapi
    user -- "HTTP/JSON" --> claimapi
    quoteapi -- "CRUD" --> db
    policyapi -- "CRUD" --> db
    claimapi -- "CRUD" --> db
    policyapi -- "Validates.uses quote" --> quoteapi
    claimapi -- "Validates.uses policy" --> policyapi
```

---

## 7. Component Design

### 7.1 Quote Service
#### Responsibilities
- Accepts user quote requests (line of business, applicant, risk details, coverage, deductible)
- Validates required fields (BU-1.1, BU-1.5)
- Applies business rule validations: allowed coverage/deductible options (BU-1.4)
- Calculates premium (BU-1.3)
- Persists quote and returns unique quote_id
- Rejects requests with missing/invalid fields or out-of-range values (per BRD validation matrix)

#### Validation Logic
- `line_of_business`: must be "Auto" or "Home"; else 422 with error
- For "Auto": require driver age, vehicle value, territory; all fields positive/within configurable ranges
- For "Home": require dwelling value, construction type, territory; validate fields
- `coverage_limits` and `deductible`: must be in permitted catalog (see §8)
- If any fail: return field-specific error (HTTP 422)

### 7.2 Policy Service
#### Responsibilities
- Issues policy from an existing 'Draft' quote
- Generates unique policy number
- Validates quote existence and convertible status (BU-2.1)
- Validates coverage and deductible options for policy issuance (BU-2.2)
- Sets effective and expiration dates (standard: 12 months, per design resolution of OQ-02)
- Persists policy and updates source quote status to 'Converted'
- Rejects issuance if quote invalid, already converted, or business rule violation

#### Validation Logic
- Quote must exist, status = 'Draft', and not yet converted
- Coverage/deductible must still be valid (BU-2.2)
- If any fail: return appropriate error (HTTP 409 or 422)

### 7.3 Claim (FNOL) Service
#### Responsibilities
- Accepts FNOL claim submissions: policy number, loss details, claimant info
- Validates required fields (BU-3.4)
- Verifies existence and 'Active' status of policy (BU-3.1, BU-3.2)
- Loss date must fall within policy term (BU-3.3)
- Persists claim, generates unique claim number
- Returns claim number on successful intake, or rejects with validation errors

#### Validation Logic
- Policy must exist and be 'Active' at date of loss
- All mandatory fields present and valid types/values
- If any fail: return field-specific error (HTTP 404, 409, or 422)

---

## 8. API Design (OpenAPI Summary)

### 8.1 Quote APIs
- `POST /quotes` — Creates and rates a quote
  - Request: {line_of_business, applicant_name, risk_attributes, coverage_limits, deductible}
  - Response: 201 (quote_id, premium, status, detail), 422 on validation error
- `GET /quotes/{quote_id}` — Retrieve quote details
  - Response: 200 (all quote detail), 404 if not found

### 8.2 Policy APIs
- `POST /policies` — Issues a new policy from an existing quote
  - Request: {quote_id, effective_date}
  - Response: 201 (policy_number, status, declarations), 409 if invalid, 422 on validation error
- `GET /policies/{policy_number}` — Retrieves policy details
  - Response: 200 (all policy detail), 404 if not found

### 8.3 FNOL/Claim APIs
- `POST /claims` — Submit a FNOL claim
  - Request: {policy_number, date_of_loss, loss_location, loss_description, claimant_name, claimant_contact}
  - Response: 201 (claim_number, status, detail), 409/422 on error
- `GET /claims/{claim_number}` — Retrieves claim details
  - Response: 200 (all claim detail), 404 if not found

**All responses standardize error payloads:** `{field, message}` for field errors; `{detail}` for business rule violations.

---

## 9. Non-Functional Requirements (NFRs)

| ID | Requirement | Value / Target |
|----|--------------------------------|---------------|
| NFR-PERF-01 | Synchronous quote, issuance, FNOL submission | All <250 ms p99 |
| NFR-DATA-01 | Referential integrity (Policy→Quote, Claim→Policy) | 100% enforced |
| NFR-UX-01  | All functions accessible from one SPA UI | 100% coverage |
| NFR-AVAIL-01 | Local demo availability (single-user) | >99% uptime |
| NFR-AUD-01 | Persistent local storage (SQLite) | Data never purged (reference scope) |


## 10. Requirements Traceability Matrix

| BRD Requirement | Design Artifact Section | Validation Mechanism |
|---|---|---|
| BR-1.1/BU-1.1 | 7.1, 8.1, 5.1 | Field validation, OpenAPI, Test Cases |
| BR-1.3/BU-1.3 | 7.1, 8.1 | Premium calculation logic, Test suite |
| BR-2.1/BU-2.1 | 7.2, 8.2, 5.2 | Policy issue endpoint, quote state transition |
| BR-3.2/BU-3.2 | 7.3, 8.3, 5.3 | FNOL claim endpoint, policy/period validation |

All other business rules are mapped similarly; further traceability maintained in test and deployment artifacts.

## 11. Assumptions

- Policy term: Fixed 12 months (design resolves OQ-02 for both lines of business)
- Quote validity: Quotes are valid for issuance until converted (OQ-01, valid indefinitely for this reference; future can restrict)
- Coverage & deductible options: See following section (§12)

---

## 12. Catalogs: Coverage Limits and Deductibles

### 12.1 Auto Insurance
- **Coverage limits (Liability):** $25,000/$50,000/$100,000 (per person/per accident/bodily injury) — choose one of:
  - 25,000/50,000, 50,000/100,000, 100,000/300,000
- **Deductibles (Collision/Comprehensive):** $250, $500, $1000

### 12.2 Homeowners Insurance
- **Dwelling Coverage options:** $100,000, $200,000, $300,000, $500,000
- **Deductibles:** $500, $1000, $2500

All validation for quote and policy issuance uses these explicit catalogs, resolving BRD dependencies D-1 (catalog) and D-2 (data model enforcement).

---

## 13. Alternatives and Rationale

### Database
- **SQLite** (chosen): meets demo, persistence, local ops, zero-admin. Limit: not production-scalable.
- **Alternatives:** PostgreSQL (more robust, external dependency), in-memory/Python dict (no persistence, lost on restart).

### API Framework
- **FastAPI**: validation, OpenAPI docs, async, simple local install (per user/BRD).
- **Alternatives:** Flask (lighter, less schema enforcement), Django (heavier; ORM/dependency overhead).

### Frontend
- **HTML/JS SPA**: chosen for browser-based, no-build simplicity. (No React/Vue — external dependency forbidden by scope.)

### Excluded by scope/business rules
- Authentication/access control, external API integration, complex underwriting, endorsement workflows, claims adjudication, fraud analytics: all noted as future enhancements (see below).

## 14. Known Limitations, Risks & Future Enhancements
- SQLite limits to demo use; not suitable for production concurrent writes.
- No authentication: unsuitable for PII or real policyholder data; demo only.
- Policy expiration/renewal, endorsement, billing, claims adjudication are out of scope; all possible for future expansion.
- Enhancements: add deductibles by peril, advanced underwriting rules, fraud detection, audit/lifecycle tracking, payment APIs per future requirements.

---

## 15. Glossary (Key P&C Terms)
- **FNOL**: First Notice of Loss, initial claim notification
- **Declarations**: Policy summary (coverages, limits, period, insured)
- **Coverage Limit**: Maximum insurer liability per category
- **Deductible**: Policyholder-paid amount before insurance applies
- **Line of Business (LOB)**: Product type — 'Auto', 'Home'
- **Premium**: Calculated price for coverage/term

---

## 16. Revision History
| Version | Date | Author | Notes |
|---------|------|--------|-------|
| 1.0 | 2026-12-01 | Solution Architect Agent | Initial end-to-end system design |
