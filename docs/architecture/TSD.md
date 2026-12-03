# Technical System Design (TSD)

**Project:** Commercial Fleet Insurance Web Application  
**Architect Agent Step:** System Architecture & Technical Specification  
**Date:** 2026-12-03

---

## 1. Solution Architecture Overview

This document specifies the technical design for the Commercial Fleet Insurance Web Application as described in the BRD and user request. The solution implements all functional and non-functional business requirements for quoting, policy administration, underwriting, premium calculation, coverage validation, and claim/loss reporting, using Python 3.11+ (FastAPI), SQLite for persistent storage, and a single-page HTML/JavaScript frontend. No authentication or external dependencies are permitted.

### 1.1 Architecture Summary

- **Frontend:** Single-page application (SPA) in HTML + JavaScript (no framework assumed) interacting with the backend via RESTful APIs.
- **Backend:** FastAPI-based Python 3.11+ application providing all business logic and data access layers, exposing OpenAPI 3.1-compliant endpoints for all workflows.
- **Database:** In-memory or file-based SQLite database, managed by backend (no external DB/process).
- **Stack:** Python 3.11+, FastAPI, SQLite, built-in Python stdlib (no extra dependencies unless integral to Python/FastAPI/SQLite itself).

### 1.2 Major System Components

- **API Controller Layer:** Maps HTTP requests to service logic, orchestrates user workflow steps.
- **Service & Domain Logic:** Implements business rules: fleet/vehicle/driver validation/scoring, underwriting, premium calcs, FNOL/claim workflow.
- **Persistence Layer:** Simple ORM/data access for all entities, enforcing referential integrity in SQLite.
- **Frontend SPA:** Dynamic HTML/JavaScript interface, making AJAX/fetch calls to backend endpoints.

### 1.3 Principal Workflows

1. **Fleet Quotation**: User enters fleet, vehicle, driver info → system validates eligibility and computes quote/premium → user refines or submits for policy.
2. **Policy Issuance/Endorsement**: User accepts quote → policy details/limits validated → policy record created/updated, documents generated.
3. **Underwriting**: Each vehicle and driver in fleet undergoes risk classification and score calculation at quote and endorsement.
4. **Loss Reporting & Claims**: User submits FNOL form (incident, involved drivers/vehicles) → backend validates, registers claim record.
5. **Coverage Limit Enforcement**: Throughout, any change triggers coverage validation; inadequate limits block progression.

### 1.4 Design Constraints & Assumptions

- **No Authentication:** All workflows accessible to any user in browser, PII masking on UI, backend rate-limited (to curb abuse).
- **No External APIs or Libraries:** Only Python/FastAPI stdlib, built-in SQLite; no external packages.
- **Single Node:** Designed for serial execution, but clear separation between layers for easy migration if needed.

---

## 2. System Architecture Diagram

The following diagram depicts core system components and data flows between the SPA, FastAPI backend, and SQLite database.

```mermaid
flowchart TD
    subgraph browser["User's Browser"]
        fe["Frontend SPA (HTML/JS)"]
    end

    subgraph api["Backend (FastAPI, Python 3.11+)"]
        api_ctrl["API Controller Layer"]
        service["Service & Domain Logic"]
        dal["Persistence Layer (SQLite ORM/DAO)"]
    end

    subgraph db["Data Store"]
        sqlite["SQLite DB"]
    end

    fe -- "AJAX/REST calls (JSON)" --> api_ctrl
    api_ctrl -- "Service Invocation" --> service
    service -- "Data Access" --> dal
    dal -- "SQL ORM/Direct" --> sqlite

    sqlite -- "Relational Data" --> dal
    dal -- "Domain Entities" --> service
    service -- "Response Data" --> api_ctrl
    api_ctrl -- "JSON Response" --> fe
end
```

---

## 3. Major Business Processes & Flows

### 3.1 Fleet Quote Management
- User submits fleet/vehicle/driver data
- System checks fleet/vehicle/driver eligibility (size, type, age, etc.), classifies risk, calculates preliminary premium
- Quote and risk summary presented to user
- User edits or submits quote for policy binding

### 3.2 Policy Administration
- Conversion of quote to policy (on user action)
- Policy, vehicles, drivers, and endorsements persisted atomically
- Digital document generation (JSON/print-friendly HTML spec)
- Track status, support amendments/renewals, complete audit trail

### 3.3 Vehicle & Driver Underwriting
- Vehicle validation (type, year, use, history)
- Driver validation (age, license, accident points, experience)
- Risk scoring w/ configurable parameters (e.g., weightings for accidents, age tiers)

### 3.4 Premium Calculation
- Factor-based, transparent calculation (vehicle type, usage, driver, radius, history)
- Applies surcharges for risk triggers, discounts for clean records
- Supports per-vehicle/driver/fleet blended pricing

### 3.5 Coverage Validation
- Checks coverage amounts vs. regulatory minimums/maximums
- Prevents non-compliant policies at quote or endorsement
- User-facing advisories and error explanations

### 3.6 Loss Reporting & Claims
- FNOL submitted on eligible policy only
- Mandatory incident/vehicle/driver fields
- Registers claim and links to policy, blocks duplicates
- Claim status and audit history tracked

---

## 4. Domain Model & Database Schema

### 4.1 Entity Relationship Diagram (ERD)

```mermaid
erDiagram
    FLEET ||--o{ VEHICLE : "owns"
    FLEET ||--o{ DRIVER : "employs"
    FLEET ||--o{ POLICY : "has"
    POLICY ||--o{ VEHICLE : "covers"
    POLICY ||--o{ DRIVER : "includes"
    POLICY ||--o{ ENDORSEMENT : "may have"
    POLICY ||--o{ CLAIM : "may have"
    CLAIM }o--|| VEHICLE : "about"
    CLAIM }o--|| DRIVER : "involves"

    FLEET {
      id INTEGER PK
      name TEXT
      business_info TEXT
      op_radius INTEGER
    }
    VEHICLE {
      id INTEGER PK
      fleet_id INTEGER FK
      type TEXT
      year INTEGER
      usage TEXT
      maintenance TEXT
      risk_score REAL
    }
    DRIVER {
      id INTEGER PK
      fleet_id INTEGER FK
      name TEXT
      age INTEGER
      license_type TEXT
      license_status TEXT
      accident_pts INTEGER
      experience INTEGER
      risk_score REAL
    }
    QUOTE {
      id INTEGER PK
      fleet_id INTEGER FK
      summary TEXT
      premium REAL
      created_at DATETIME
      status TEXT
    }
    POLICY {
      id INTEGER PK
      fleet_id INTEGER FK
      quote_id INTEGER FK
      coverage_limit REAL
      terms TEXT
      status TEXT
      issued_at DATETIME
    }
    ENDORSEMENT {
      id INTEGER PK
      policy_id INTEGER FK
      change_desc TEXT
      created_at DATETIME
    }
    CLAIM {
      id INTEGER PK
      policy_id INTEGER FK
      incident_date DATETIME
      location TEXT
      description TEXT
      status TEXT
      created_at DATETIME
    }
```

### 4.2 Table Summary
- **Fleet:** Unique business fleets (with operation radius)
- **Vehicle:** All vehicles, attributes for eligibility/risk
- **Driver:** All drivers, attributes for eligibility/risk
- **Quote:** Fleet + risk summary, premium, status
- **Policy:** Bound policy object, coverage, terms, track issuance
- **Endorsement:** Policy changes/audit
- **Claim:** FNOL and claim tracking

### 4.3 Data Integrity & Audit
- All FKs enforced
- All status-changing actions recorded with timestamp
- Sensitive fields (PII, accident history) masked in UI as needed

---

## 5. API & Interface Design

### 5.1 Endpoint Summary
All endpoints under `/api/v1/`, stateless, open (no auth), JSON request/response.

| Path | Method | Description |
|------|--------|-------------|
| /fleets | GET, POST | List, create fleets |
| /fleets/{id} | GET, PUT, DELETE | Get/update/delete fleet |
| /vehicles | GET, POST | List/add vehicle(s) |
| /vehicles/{id} | GET, PUT, DELETE | Get/update/delete vehicle |
| /drivers | GET, POST | List/add driver(s) |
| /drivers/{id} | GET, PUT, DELETE | Get/update/delete driver |
| /quotes | POST | Create fleet quote (fleet+vehicle+driver info) |
| /quotes/{id} | GET | Fetch quote with details |
| /policies | POST | Issue policy from quote |
| /policies/{id} | GET, PUT, DELETE | Get/update/delete policy |
| /endorsements | POST | Create endorsement/change on policy |
| /fnol | POST | First notice of loss, create claim |
| /claims/{id} | GET | Claim status/details |

### 5.2 Typical API Call Sequences
- **New Quote:** POST /fleets → POST /vehicles (for fleet) → POST /drivers (for fleet) → POST /quotes → GET /quotes/{id}
- **Issue Policy:** POST /policies (quote_id, coverage) → GET /policies/{id}
- **Endorsement:** POST /endorsements (policy_id, changes)
- **Report Loss:** POST /fnol (policy_id, details)
- **Track Claim:** GET /claims/{id}

### 5.3 OpenAPI Spec
- All endpoints described via OpenAPI 3.1 (FastAPI auto-docs at /docs)

### 5.4 User Interface Flows
- Dynamic single-page UI shows quote/policy/claim screens
- AJAX calls per above API
- PII masked where displayed

---
## 6. Core Business Logic & Rules Implementation

### 6.1 Fleet Eligibility Validation
- Enforced at /quotes
- Min/max fleet size (e.g., 2–500), operation region
- Only eligible vehicle types/usage allowed
- Non-compliant fleets blocked, advisories returned

### 6.2 Vehicle & Driver Risk Classification and Scoring
- Vehicles classified by type, usage, year, maintenance; scored accordingly
- Drivers scored (age, license, accident pts, experience)
- All cutoffs/configurable within allowed parameters in service code, not database

### 6.3 Premium Calculation
- Premium = base (vehicle type) × usage, radius factor, driver risk, loss history modifier
- Surcharges for high-risk; discounts for verified safety or clean records
- Values exposed to UI for transparency

### 6.4 Policy Issuance & Endorsement Validation
- Policy/endorsement only if all eligibility and coverage rules pass
- Change triggers full reevaluation; atomic update
- Complete audit trail (policy record retains all changes)

### 6.5 Coverage Limit Validation
- All coverage checked vs. min/max allowed limits (enforced on policy issue/update)
- Rejection/advisory on validation failure

### 6.6 Loss Reporting / FNOL & Claim Registration
- FNOL endpoint requires all mandatory fields, blocks duplicates
- Claims linked to valid/active policy only; status tracked

---

## 7. Non-Functional Requirements (NFRs)

| NFR Category    | Requirement                                           | Justification/Notes                   |
|-----------------|------------------------------------------------------|---------------------------------------|
| Performance     | < 2 sec response for quote/policy ops @ ≤50 users    | User experience benchmark             |
| Scalability     | 10,000 policies, 100,000 vehicles, 20,000 claims     | Fits SQLite storage, single-node perf |
| Availability    | ≥99.5% uptime/month                                  | Single process, local SQLite          |
| Data Integrity  | Enforce referential integrity, no silent loss        | SQLite FKs, explicit error handling   |
| Usability       | SPA, accessible UI (WCAG 2.1 AA), no login           | UX for carriers, demo/test            |
| Security        | No auth; PII always masked in UI; backend rate limit | Regulatory/safety, DoS mitigation     |
| Maintainability | Modular, well-documented code, open stack            | Easy to handoff, fully open-source    |

---

## 8. Observability

| Metric/Signal              | Collection Point              | Dashboard/Alert                          |
|----------------------------|-------------------------------|------------------------------------------|
| API request/response times | FastAPI middleware            | API latency/availability chart           |
| Quote/policy ops count     | API service (quote, policy)   | Volume trends, anomalies                 |
| Failed validations/errors  | API service, error handler    | Error log stream, high-error alert       |
| FNOL/Claim submissions     | Claim service                 | Claims per period, drops, duplicates     |
| Audit log                  | Data layer (writes/updates)   | Per-entity change/feed for admin/debug   |

- All logs stored in SQLite (audit/event/counter tables)
- Simple admin screen for viewing logs and top-line metrics
- Alert thresholds: if 5+ validation errors in 1 min, admin alert; if latency > 1s on 10%+ ops, performance alert

---

## 9. Scalability & Capacity Plan

| Component      | Scaling Model   | Capacity Assumptions                     |
|---------------|-----------------|------------------------------------------|
| FastAPI App   | Process/thread  | 50 concurrent users, 5 req/s peak        |
| SQLite        | Local file      | 10,000 policies, 100,000 vehicles/drivers|
| Browser SPA   | Static HTML/JS  | Unlimited, stateless                    |

- SQLite WAL mode; keep DB <1GB for perf (<200K rows typical)
- All CRUD APIs paginated for large entities

---

## 10. Module Dependencies

| Module             | Depends On        | Description                                    |
|--------------------|------------------|------------------------------------------------|
| Frontend SPA       | API Controller   | Consumes backend API via AJAX                  |
| API Controller     | Domain Services  | HTTP routing; exposes business ops             |
| Domain Services    | Persistence      | All insurance logic; uses DAOs                 |
| Persistence (DAO)  | SQLite           | Data access, referential integrity             |
| SQLite DB          | None             | File or memory-mode RDBMS                      |

### Dependency Graph
```mermaid
flowchart TD
    fe["Frontend SPA"] --> api["API Controller"]
    api --> svc["Domain Services"]
    svc --> dao["Persistence/DAO"]
    dao --> sqlite["SQLite DB"]
```

---
## 11. Architecture Decision Records (ADRs)

### ADR-001: Python 3.11+ & FastAPI
- **Status:** Accepted (2026-12-03)
- **Context:** Language and API stack selection for ease, popularity.
- **Decision:** Use latest Python, FastAPI for async/non-blocking, built-in OpenAPI, and async IO.
- **Alternatives:** Flask (less async/typing support), Django (heavier, ORM-centric, too much for this scale).
- **Consequences:** Rapid dev, great docs, easy for Python devs.

### ADR-002: SQLite Only; No External DB
- **Status:** Accepted (2026-12-03)
- **Context:** Data persistence with no external infra/node.
- **Decision:** SQLite, file or in-memory depending on deploy.
- **Alternatives:** PostgreSQL/MySQL (external deps, against constraints), in-memory Python structures (no audit/data loss).
- **Consequences:** Zero admin, safe, sufficient for data volumes required.

### ADR-003: No Authentication
- **Status:** Accepted (2026-12-03)
- **Context:** Usability for demo/POC/workshop/low-risk carrier use.
- **Decision:** No logins or identities anywhere.
- **Alternatives:** Lightweight JWT, session tokens, OpenID Connect.
- **Consequences:** No user control, potential for DoS/abuse/scenario requirements. Rate limiting added as mitigation.

### ADR-004: SPA Frontend, No JS Framework
- **Status:** Accepted (2026-12-03)
- **Context:** Simplicity, no dependencies, meets demo/test scope.
- **Decision:** Raw JS/HTML SPA, AJAX + fetch calls to API endpoints.
- **Alternatives:** React/Vue (nice dexterity, but dependency-free mandated).
- **Consequences:** Lightweight, but harder maintain for large UI; best fit for demo/small-team.

### ADR-005: Business Logic by Service Layer; Config in Code
- **Status:** Accepted (2026-12-03)
- **Context:** Where to hold logic/rules for fleet/driver/vehicle scoring, etc.
- **Decision:** All business rules/scores live in Python service code, not DB or config file, for portability and zero-dependency.
- **Alternatives:** Config from DB/yaml/toml; external rule engine.
- **Consequences:** Single deployable, but changes require code edit/redeploy.

---

## 12. Appendix: Key Sample Business Rules (Illustrative)

### 12.1 Fleet Eligibility
- Fleet size: 2 ≤ N ≤ 500
- Permitted vehicles: sedans, light trucks, cargo vans (exclude motorcycles/farm equipment)
- Operation radius: ≤ 150 miles for standard risk; >150 triggers surcharge

### 12.2 Vehicle and Driver Rules
- Vehicle year: ≥ 2010
- Driver age: ≥ 21
- Driver license: Valid, active; no suspensions
- Accident points (last 3 years): ≤ 3 for eligibility; >3 triggers decline or surcharge

### 12.3 Premium Calculation (Sample)
- Base per vehicle (
  - sedan: $400/year
  - light truck/cargo: $600/year
)
- +10% premium for operation radius >150 miles
- −5%/vehicle with zero loss and drivers with no accidents
- +20% per driver with >2 accident points (max 2x base)

### 12.4 Coverage Minimum/Maximum
- Min limit: $500,000 liability/vehicle
- Max limit: $3,000,000 liability/vehicle

### 12.5 FNOL/Claim
- Incident date, location, involved vehicle(s)/driver(s), summary required
- Duplicate check on policy+incident date/vehicle

---

**End of TSD**
