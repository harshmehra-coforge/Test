
# Technical Specification Document
## Commercial Fleet Insurance Web Application

**Date:** 2026-12-03
**Version:** 1.0
**Status:** Draft

---

## Document Approach

**Project profile:**
- **Archetype:** Single-process transactional web/API application (monolithic modular backend), no async/event-driven component and no external integrations.
- **Interaction style:** Synchronous HTTP/JSON between a single-page browser UI and a FastAPI backend; in-process service-to-service calls (no network hops between internal modules).
- **Functional scope:** 4 capabilities from BRD §6 — Fleet Quote Management (BR-1.x), Vehicle & Driver Underwriting (BR-2.x), Policy Administration (BR-3.x), Loss Reporting (BR-4.x).
- **Data profile:** Relational, low volume (demo scale, fleets ≤ 50 vehicles), local SQLite file, no PII beyond names/DOB, no payment data.
- **Integrations:** None — BRD explicitly excludes telematics, DMV/MVR, credit bureau, payment gateway (BRD §5 Out of Scope).
- **Security:** No authentication by design (NFR-SEC-01); single implicit role; trusted/local deployment only.
- **Compliance:** No regulatory/state-filing scope (BRD A-06).

**Mode:** **STANDARD** (4 capabilities / ~9 internal modules, no external integrations, no regulation, but a non-trivial rules engine — rating, underwriting, lifecycle validation — across 3 stateful entity types). Full coverage of every signalled facet; no DEEP-level exhaustive treatment since there is no multi-region, multi-tenant, or compliance complexity.

**Technology stack:** Fixed by explicit user/BRD instruction (overrides the Azure-default stack):
- **Backend:** Python 3.12 + FastAPI (async-capable, used synchronously here since SQLite has no true async driver benefit at this scale), Pydantic v2 for request/response validation.
- **Database:** SQLite (file-based, local), accessed via SQLAlchemy 2.0 ORM with the synchronous engine.
- **Frontend:** Single-page HTML/JavaScript/CSS (`index.html`, `app.js`, `styles.css`), vanilla JS with `fetch()` — no SPA framework, consistent with NFR-UX-01's "no page-reload multi-page navigation" requirement and the BRD's explicit no-build-step intent.
- **Deployment:** Single local OS process (`uvicorn`), no containers/cloud required; a Docker option is offered for portability (see §9).
- No cloud, messaging broker, cache, or identity provider is introduced — none has a signal in the BRD, and adding one would violate the BRD's explicit "no external services" scope (BRD §5, A-05/A-06).

**Tailoring table:**

| Topic | Included / Omitted | Reason (signal) |
|---|---|---|
| Architecture & components | Included | Always; 4 capabilities, 5 domain modules |
| Key runtime flows | Included | BR-1.x–BR-4.x multi-step flows (quote→rate, issue, endorse, FNOL) |
| Domain & business rules / rating engine | Included | BR-2.x, BU-1.x–BU-4.x — non-trivial eligibility/rating logic |
| State lifecycles | Included | BRD §7 Quote/Policy/Claim lifecycles (explicit state tables) |
| Data design (SQLite/SQLAlchemy) | Included | BRD §9 Data Dictionary — 10 entities |
| REST API contracts | Included | FastAPI is the explicit backend; UI consumes it over HTTP |
| Frontend architecture | Included | NFR-UX-01 single-page app requirement |
| Security & data protection | Included (scaled down) | NFR-SEC-01 — no-auth is itself a security decision requiring documentation |
| Events & messaging | **Omitted** | No broker in stack; no async requirement in BRD |
| External integrations | **Omitted** | BRD §5 explicitly excludes all external systems |
| Multi-tenancy | **Omitted** | Single implicit user/tenant (A-05) |
| Compliance & data protection (regulatory) | **Omitted** | A-06 — no regulation in scope |
| Migration & cut-over | **Omitted** | Greenfield system, no legacy replacement |
| NFRs & capacity | Included | NFR-PERF-01, NFR-AVAIL-01, NFR-DATA-01 quantified in BRD §11 |
| Deployment & scaling | Included | Local process + optional container, per BRD §11 NFR-AVAIL-01 |
| Module dependencies | Included | Always (anchor 12) |
| Observability | Included | Always (anchor 10), scaled to a single-process app |
| Scalability & capacity | Included | Always (anchor 11), scaled to demo-scale targets |
| Architecture Decision Records | Included | Always (anchor 13); 5 ADRs (STANDARD minimum) |
| Resilience & DR | Included (lightweight) | Single SQLite file — backup/restore still needed |
| Roadmap, risks & assumptions | Included | BRD §12/§14/§15 carry forward open questions and risks |

---

## 1. Purpose, Scope and Key Decisions

### 1.1 Purpose
Deliver a self-contained **Commercial Fleet Insurance** web application that lets underwriting, policy administration, and claims-intake functions quote, underwrite, issue, endorse, and register losses for small-to-mid commercial vehicle fleets — end to end, locally, with no authentication and no external dependencies — implementing every business rule in BRD §6–§8.

### 1.2 Scope
**In scope (maps to BRD §5 In Scope):** fleet quote creation (BR-1.x); vehicle risk classification and driver eligibility/scoring (BR-2.x); premium calculation; coverage-limit validation; policy issuance and endorsement (BR-3.x); FNOL submission and claim registration (BR-4.x); single-page frontend; SQLite persistence; no login.

**Out of scope (maps to BRD §5 Out of Scope):** authentication/authorization/RBAC; billing/payment processing; telematics; external DMV/MVR/credit checks; claims adjudication/settlement; fraud detection; renewal automation; localization; regulatory filing; any third-party integration.

### 1.3 Key Architectural Decisions

| # | Decision | Chosen Option | Rationale (BRD link) | ADR |
|---|---|---|---|---|
| 1 | Architecture style | Modular monolith (single FastAPI process, layered: router → service → repository) | No scale/integration driver for microservices; BRD demands a single runnable local app (OBJ-05, NFR-AVAIL-01) | ADR-001 |
| 2 | Database | SQLite via SQLAlchemy ORM | BRD mandates SQLite explicitly; ORM gives portability to PostgreSQL later without rewriting business logic | ADR-002 |
| 3 | Rating/underwriting logic placement | Dedicated in-process **Rating Engine** module, versioned rule tables, not hard-coded per-endpoint | BR-2.7 traceability requirement; BU rules reused by Quote (6.1) and Policy (6.3) endorsement re-validation | ADR-003 |
| 4 | Frontend | Vanilla single-page HTML/JS, no build step | NFR-UX-01 explicit single-page, no-reload requirement; avoids adding a Node build pipeline the BRD does not ask for | ADR-004 |
| 5 | Authentication | None (open access within deployment) | NFR-SEC-01 explicit "no authentication"; documented as a hard operational constraint, not a gap | ADR-005 |
| 6 | Deterministic rating persistence | Every classification/score/premium/status decision persisted with the rule-version used | NFR-DATA-01, BR-2.7 | ADR-003 |

### 1.4 Out-of-Scope Confirmation
Consistent with BRD §5: no auth, no billing, no telematics, no external APIs, no claims settlement beyond `Open` registration, no multi-region/currency, no regulatory filing.

---

## 2. System Architecture

### 2.1 Component Overview
The system is a **layered modular monolith**: one FastAPI process exposes four routers (one per capability), each delegating to a domain service; all rating/eligibility logic is centralized in a shared **Rating Engine** module so it is defined once and reused by both initial quoting (6.1) and policy endorsement re-validation (6.3), per BU-2.5 and BR-3.6/BR-3.7. All persistence goes through a SQLAlchemy repository layer onto a single SQLite file.

```mermaid
flowchart TD
    subgraph client["Client Tier"]
        ui["Single-Page Web UI (index.html + app.js)"]
    end
    subgraph api["API Layer (FastAPI)"]
        qr["Quote Router"]
        ur["Underwriting Router"]
        pr["Policy Router"]
        cr["Claims Router"]
    end
    subgraph domain["Domain / Service Layer"]
        qs["Quote Service"]
        us["Underwriting Service"]
        ps["Policy Service"]
        cs["Claims Service"]
        re["Rating Engine"]
    end
    subgraph data["Data Access Layer"]
        repo["SQLAlchemy Repositories"]
    end
    subgraph storage["Storage"]
        db[("SQLite (fleet_insurance.db)")]
    end

    ui -->|"HTTPS/JSON (local)"| qr
    ui -->|"HTTPS/JSON (local)"| ur
    ui -->|"HTTPS/JSON (local)"| pr
    ui -->|"HTTPS/JSON (local)"| cr

    qr -->|"in-process call"| qs
    ur -->|"in-process call"| us
    pr -->|"in-process call"| ps
    cr -->|"in-process call"| cs

    qs -->|"in-process call"| us
    qs -->|"in-process call"| re
    us -->|"in-process call"| re
    ps -->|"in-process call"| us
    ps -->|"in-process call"| re
    cs -->|"in-process call"| ps

    qs --> repo
    us --> repo
    ps --> repo
    cs --> repo
    repo -->|"SQL (sync, pooled)"| db
```

### 2.2 Component Responsibilities

| Component | Responsibility | Key BRD IDs |
|---|---|---|
| Single-Page Web UI | Fleet/vehicle/driver data entry, quote display with premium breakdown, policy/endorsement forms, FNOL form; all 4 capabilities on one page via client-side view switching | NFR-UX-01 |
| Quote Router / Quote Service | Create fleets+vehicles+drivers, orchestrate eligibility→classification→rating, manage Quote lifecycle | BR-1.1–BR-1.10 |
| Underwriting Router / Underwriting Service | Vehicle risk classification, driver eligibility validation, driver risk scoring | BR-2.1–BR-2.7 |
| Rating Engine | Stateless rule evaluation: fleet eligibility, vehicle risk tier, driver eligibility/score, premium calculation, coverage-limit bounds; versioned rule constants | BR-1.4–BR-1.6, BR-2.1–BR-2.4, BU-2.1–BU-2.4, BU-3.2 |
| Policy Router / Policy Service | Issue policy from Bound quote, manage endorsements, coverage limits, policy lifecycle | BR-3.1–BR-3.10 |
| Claims Router / Claims Service | FNOL intake, policy/vehicle/driver validity checks, claim registration | BR-4.1–BR-4.7 |
| SQLAlchemy Repositories | CRUD + transactional persistence for all 10 entities | BRD §9 Data Dictionary |
| SQLite Storage | Single-file durable storage, no server process | NFR-AVAIL-01 |

### 2.3 Deployment Topology (preview)
Single process, single file — see §9 Deployment & Operations for the full diagram and scaling/DR treatment.

## 3. Key Runtime Flows

### 3.1 Flow: Create & Rate a Fleet Quote (BR-1.1–BR-1.9, BU-1.1–BU-1.3)

```mermaid
sequenceDiagram
    participant UI as Web UI
    participant QR as Quote Router
    participant QS as Quote Service
    participant US as Underwriting Service
    participant RE as Rating Engine
    participant DB as SQLite

    UI->>QR: POST /quotes (fleet, vehicles[], drivers[])
    QR->>QS: create_quote(payload)
    QS->>DB: insert Fleet, Vehicle[], Driver[], Quote(Draft)
    QS->>RE: check_fleet_eligibility(fleet, vehicles)
    alt fleet ineligible
        RE-->>QS: ineligible(reason)
        QS->>DB: update Quote.status = Declined
        QS-->>QR: 200 QuoteResult(Declined, reason)
    else fleet eligible
        RE-->>QS: eligible
        QS->>US: classify_and_score(vehicles, drivers)
        US->>RE: classify_vehicle(type, usage, radius) per vehicle
        US->>RE: validate_driver_eligibility(age, accidents) per driver
        RE-->>US: risk_class[], eligibility[], risk_score[]
        US->>DB: update Vehicle.risk_class, Driver.eligibility_status/risk_score
        US-->>QS: underwriting results
        alt any vehicle/driver ineligible
            QS->>DB: update Quote.status = Referred
            QS-->>QR: 200 QuoteResult(Referred, exclusions)
        else all eligible
            QS->>RE: calculate_premium(vehicles, drivers, risk_classes, scores)
            RE-->>QS: total_premium, per_vehicle_breakdown
            QS->>DB: update Quote.status = Quoted, total_premium
            QS-->>QR: 200 QuoteResult(Quoted, premium breakdown)
        end
    end
    QR-->>UI: QuoteResult JSON
```

Covers BR-1.1–BR-1.7, BR-1.9, BU-1.1, BU-1.2, BU-1.3. The `alt` branches are the only three terminal states reachable directly from Draft (Declined, Referred, Quoted), matching BRD §7.1.

### 3.2 Flow: Issue Policy from Bound Quote with Re-Validation (BR-3.1–BR-3.4)

```mermaid
sequenceDiagram
    participant UI as Web UI
    participant PR as Policy Router
    participant PS as Policy Service
    participant US as Underwriting Service
    participant RE as Rating Engine
    participant DB as SQLite

    UI->>PR: POST /policies/{quote_id}/issue
    PR->>PS: issue_policy(quote_id)
    PS->>DB: fetch Quote
    alt quote.status != Bound
        PS-->>PR: 409 Conflict (BU-3.1)
    else quote.status == Bound
        PS->>US: revalidate(vehicles, drivers)
        US->>RE: re-check eligibility/classification
        alt any vehicle/driver now ineligible
            RE-->>US: ineligible
            US-->>PS: validation failed
            PS-->>PR: 422 Unprocessable (BR-3.4)
        else all still eligible
            PS->>RE: validate_coverage_limits(selected limits)
            alt limit out of bounds
                RE-->>PS: violation(coverage_type, bound)
                PS-->>PR: 422 Unprocessable (BU-3.2)
            else limits valid
                PS->>DB: insert Policy(Issued, policy_number, effective/expiration)
                PS->>DB: insert CoverageLimit[]
                PS-->>PR: 201 Policy
            end
        end
    end
    PR-->>UI: Policy JSON or error
```

The identical re-validation path (US→RE) is reused for endorsements that add a vehicle/driver (BR-3.6) and for coverage changes (BR-3.7) — the endorsement endpoint calls the same `revalidate` / `validate_coverage_limits` Rating Engine functions, only scoped to the changed item(s), then records the result as an `Endorsement` row with the premium delta (BR-3.8).

### 3.3 Flow: FNOL Submission & Claim Registration (BR-4.1–BR-4.6, BU-4.1–BU-4.3)

```mermaid
sequenceDiagram
    participant UI as Web UI
    participant CR as Claims Router
    participant CS as Claims Service
    participant PS as Policy Service
    participant DB as SQLite

    UI->>CR: POST /claims (FNOL payload)
    CR->>CS: register_claim(fnol)
    CS->>PS: get_policy(policy_number)
    PS->>DB: fetch Policy
    alt policy not found
        PS-->>CS: not found
        CS-->>CR: 404 Not Found
    else policy found
        PS-->>CS: policy, vehicles[], drivers[]
        alt policy.status not in (Issued, Endorsed) as of loss_date
            CS-->>CR: 422 Policy not active (BU-4.1)
        else policy active
            alt loss_date < policy.effective_date or report_date < loss_date
                CS-->>CR: 400 Invalid dates (BU-4.3, BR-4.6)
            else dates valid
                alt vehicle/driver not on policy as of loss_date
                    CS-->>CR: 422 Vehicle/driver not covered (BU-4.2)
                else vehicle/driver valid
                    CS->>DB: insert Claim(status=Open, claim_number)
                    CS-->>CR: 201 Claim
                end
            end
        end
    end
    CR-->>UI: Claim JSON or error
```

---

## 4. Domain Rules & Rating Engine Design

The **Rating Engine** (`rating_engine.py`) is a pure, stateless module of deterministic functions (NFR-DATA-01) called by both Quote and Policy services, so every rule is defined exactly once. Numeric thresholds are pending Pricing/Actuarial confirmation (BRD OQ-02, OQ-04); this TSD implements BRD Assumptions A-01–A-04 as **centrally configurable constants** in `rating_rules.py`, versioned via the `RiskRuleVersion` table (BR-2.7) so a rule change does not require redeploying business logic elsewhere.

### 4.1 Fleet Eligibility (BR-1.4, BU-1.2)

| Rule | Condition | Outcome |
|---|---|---|
| FE-01 | `num_vehicles == 0` | Fleet ineligible → Quote Declined (BU-1.1) |
| FE-02 | Any vehicle type/usage combination unsupported (e.g., hazmat transport) | Fleet ineligible → Quote Declined (BR-2.6) |
| FE-03 | All vehicles and drivers otherwise valid | Fleet eligible → proceed to classification |

### 4.2 Vehicle Risk Classification (BR-2.1, BR-2.2, BU-2.3, BU-2.4)

| Rule | Condition | Risk Tier |
|---|---|---|
| VC-01 | `vehicle_type in {van, light_truck}` AND `usage_class == local` | Standard |
| VC-02 | `vehicle_type in {van, light_truck}` AND `radius_of_operation > 200 mi` (A-03) | Moderate |
| VC-03 | `vehicle_type in {heavy_truck, trailer}` (BU-2.4) | Moderate (base), escalates to High if `usage_class == long_haul` |
| VC-04 | `usage_class == long_haul` AND `radius_of_operation > 200 mi` (BU-2.3) | High |

### 4.3 Driver Eligibility & Risk Scoring (BR-2.3, BR-2.4, BU-2.1, BU-2.2)

| Rule | Condition | Outcome |
|---|---|---|
| DE-01 | `age < 21` (A-01) | Ineligible |
| DE-02 | `age > 70` (A-01) | Eligible, flagged for Referral |
| DE-03 | `at_fault_accidents_in_lookback(years=3) > 3` (A-02) | Ineligible |
| DE-04 | License status != `valid` | Ineligible |
| DS-01 | Risk score = `base_score(age_band) + accident_penalty(count)` — e.g., age 21–25: +15, 26–65: +0, 66–70: +10; each at-fault accident: +10 | Numeric score 0–100, input to premium factor |

### 4.4 Premium Calculation (BR-1.6)

```
vehicle_premium = base_rate[vehicle_type]
                 × usage_factor[usage_class]
                 × radius_factor[radius_of_operation]
                 × (1 + driver_risk_score / 100)
                 × risk_tier_multiplier[risk_tier]   # Standard=1.0, Moderate=1.3, High=1.75

fleet_total_premium = Σ vehicle_premium (for every rated vehicle on the quote)
```
Base rates and factors live in `rating_rules.py` as a versioned dict keyed by `RiskRuleVersion.version_id`, satisfying BR-2.7's audit requirement — a historical quote's premium can always be recomputed from its stored `rule_version` plus stored inputs (NFR-DATA-01).

### 4.5 Coverage Limit Validation (BR-3.3, BU-3.2)

| Coverage Type | Minimum (A-04) | Maximum (A-04) |
|---|---|---|
| Liability (combined single limit) | $750,000 | $2,000,000 |
| Physical damage (per vehicle) | $25,000 | Vehicle stated value |

Values are Assumption A-04 defaults pending Pricing/Actuarial confirmation (OQ-04); stored in the same versioned `rating_rules.py` table as §4.2–4.4.

## 5. State Lifecycles

### 5.1 Quote Lifecycle (BRD §7.1)

```mermaid
stateDiagram-v2
    [*] --> Draft
    Draft --> Quoted: fleet eligible, all vehicles/drivers classified
    Draft --> Declined: fleet ineligible (BU-1.2)
    Quoted --> Referred: one or more risks need manual review (BU-1.3)
    Quoted --> Bound: underwriter accepts
    Quoted --> Expired: effective date passes without binding
    Referred --> Quoted: underwriter approves
    Referred --> Declined: underwriter rejects
    Referred --> Expired: effective date passes without binding
    Bound --> [*]: converted to Policy
    Declined --> [*]
    Expired --> [*]
```

### 5.2 Policy Lifecycle (BRD §7.2)

```mermaid
stateDiagram-v2
    [*] --> Issued: policy issued from Bound quote (BU-3.1)
    Issued --> Endorsed: endorsement applied (BR-3.5)
    Endorsed --> Endorsed: further endorsement applied
    Issued --> Cancelled: manual cancellation or last vehicle removed (BU-3.4)
    Endorsed --> Cancelled: manual cancellation or last vehicle removed (BU-3.4)
    Issued --> Expired: expiration date reached (BU-3.5)
    Endorsed --> Expired: expiration date reached (BU-3.5)
    Issued --> NonRenewed: term ends without renewal
    Endorsed --> NonRenewed: term ends without renewal
    Cancelled --> [*]
    Expired --> [*]
    NonRenewed --> [*]
```

Only `Issued` and `Endorsed` are "active" for endorsement/claim eligibility (BR-3.10, BU-4.1).

### 5.3 Claim Lifecycle (BRD §7.3)
`(no claim)` → FNOL validated (BR-4.1–BR-4.6) → `Open` (BR-4.4). No further transitions are in scope (claims adjudication/settlement excluded per BRD §5).

---

## 6. Data Design

### 6.1 Entity-Relationship Model

```mermaid
erDiagram
    FLEET ||--o{ VEHICLE : owns
    FLEET ||--o{ DRIVER : employs
    FLEET ||--o{ QUOTE : requests
    QUOTE ||--o{ QUOTE_VEHICLE : rates
    QUOTE ||--o{ QUOTE_DRIVER : rates
    VEHICLE ||--o{ QUOTE_VEHICLE : "rated on"
    DRIVER ||--o{ QUOTE_DRIVER : "rated on"
    QUOTE ||--o| POLICY : "issues (Bound only)"
    POLICY ||--o{ COVERAGE_LIMIT : has
    POLICY ||--o{ ENDORSEMENT : accumulates
    POLICY ||--o{ CLAIM : "covers (as of loss date)"
    VEHICLE ||--o{ CLAIM : "involved in"
    DRIVER ||--o{ CLAIM : "involved in"
    RISK_RULE_VERSION ||--o{ VEHICLE : "classified by"
    RISK_RULE_VERSION ||--o{ DRIVER : "scored by"

    FLEET {
        int fleet_id PK
        string name
        string business_type
        int num_vehicles
        date requested_effective_date
        string status
    }
    VEHICLE {
        int vehicle_id PK
        int fleet_id FK
        string vin
        string type
        string usage_class
        string radius_of_operation
        decimal value
        string risk_class
        int rule_version_id FK
    }
    DRIVER {
        int driver_id PK
        int fleet_id FK
        string name
        date date_of_birth
        string license_status
        int accident_count
        int lookback_years
        string eligibility_status
        int risk_score
        int rule_version_id FK
    }
    QUOTE {
        int quote_id PK
        int fleet_id FK
        string status
        date created_date
        date requested_effective_date
        decimal total_premium
    }
    QUOTE_VEHICLE {
        int quote_id FK
        int vehicle_id FK
        decimal vehicle_premium
    }
    QUOTE_DRIVER {
        int quote_id FK
        int driver_id FK
    }
    POLICY {
        int policy_id PK
        string policy_number
        int quote_id FK
        int fleet_id FK
        date effective_date
        date expiration_date
        string status
        decimal total_premium
    }
    COVERAGE_LIMIT {
        int coverage_id PK
        int policy_id FK
        string coverage_type
        decimal limit_amount
        decimal deductible
    }
    ENDORSEMENT {
        int endorsement_id PK
        int policy_id FK
        string type
        date effective_date
        string reason
        decimal premium_change
    }
    CLAIM {
        int claim_id PK
        string claim_number
        int policy_id FK
        int vehicle_id FK
        int driver_id FK
        date loss_date
        date report_date
        string loss_type
        string cause_of_loss
        decimal estimated_loss_amount
        string description
        string status
    }
    RISK_RULE_VERSION {
        int version_id PK
        date effective_date
        string rule_description
    }
```

### 6.2 SQLite DDL (via SQLAlchemy 2.0 declarative models)

```sql
CREATE TABLE fleet (
    fleet_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    business_type TEXT NOT NULL,
    num_vehicles INTEGER NOT NULL DEFAULT 0,
    requested_effective_date DATE NOT NULL,
    status TEXT NOT NULL DEFAULT 'Draft',
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE risk_rule_version (
    version_id INTEGER PRIMARY KEY AUTOINCREMENT,
    effective_date DATE NOT NULL,
    rule_description TEXT NOT NULL
);

CREATE TABLE vehicle (
    vehicle_id INTEGER PRIMARY KEY AUTOINCREMENT,
    fleet_id INTEGER NOT NULL REFERENCES fleet(fleet_id) ON DELETE CASCADE,
    vin TEXT NOT NULL,
    type TEXT NOT NULL CHECK (type IN ('van','light_truck','heavy_truck','trailer')),
    usage_class TEXT NOT NULL CHECK (usage_class IN ('local','intermediate','long_haul','livery')),
    radius_of_operation TEXT NOT NULL,
    value DECIMAL(12,2) NOT NULL CHECK (value > 0),
    risk_class TEXT,
    rule_version_id INTEGER REFERENCES risk_rule_version(version_id),
    UNIQUE (fleet_id, vin)
);
CREATE INDEX ix_vehicle_fleet ON vehicle(fleet_id);

CREATE TABLE driver (
    driver_id INTEGER PRIMARY KEY AUTOINCREMENT,
    fleet_id INTEGER NOT NULL REFERENCES fleet(fleet_id) ON DELETE CASCADE,
    name TEXT NOT NULL,
    date_of_birth DATE NOT NULL,
    license_status TEXT NOT NULL CHECK (license_status IN ('valid','suspended','expired')),
    accident_count INTEGER NOT NULL DEFAULT 0 CHECK (accident_count >= 0),
    lookback_years INTEGER NOT NULL DEFAULT 3,
    eligibility_status TEXT,
    risk_score INTEGER,
    rule_version_id INTEGER REFERENCES risk_rule_version(version_id)
);
CREATE INDEX ix_driver_fleet ON driver(fleet_id);

CREATE TABLE quote (
    quote_id INTEGER PRIMARY KEY AUTOINCREMENT,
    fleet_id INTEGER NOT NULL REFERENCES fleet(fleet_id),
    status TEXT NOT NULL DEFAULT 'Draft'
        CHECK (status IN ('Draft','Quoted','Referred','Declined','Bound','Expired')),
    created_date DATE NOT NULL DEFAULT CURRENT_DATE,
    requested_effective_date DATE NOT NULL,
    total_premium DECIMAL(12,2),
    CHECK (requested_effective_date >= created_date)
);
CREATE INDEX ix_quote_fleet_status ON quote(fleet_id, status);

CREATE TABLE quote_vehicle (
    quote_id INTEGER NOT NULL REFERENCES quote(quote_id) ON DELETE CASCADE,
    vehicle_id INTEGER NOT NULL REFERENCES vehicle(vehicle_id),
    vehicle_premium DECIMAL(12,2),
    PRIMARY KEY (quote_id, vehicle_id)
);

CREATE TABLE quote_driver (
    quote_id INTEGER NOT NULL REFERENCES quote(quote_id) ON DELETE CASCADE,
    driver_id INTEGER NOT NULL REFERENCES driver(driver_id),
    PRIMARY KEY (quote_id, driver_id)
);

CREATE TABLE policy (
    policy_id INTEGER PRIMARY KEY AUTOINCREMENT,
    policy_number TEXT NOT NULL UNIQUE,
    quote_id INTEGER NOT NULL REFERENCES quote(quote_id),
    fleet_id INTEGER NOT NULL REFERENCES fleet(fleet_id),
    effective_date DATE NOT NULL,
    expiration_date DATE NOT NULL,
    status TEXT NOT NULL DEFAULT 'Issued'
        CHECK (status IN ('Issued','Endorsed','Cancelled','Expired','NonRenewed')),
    total_premium DECIMAL(12,2) NOT NULL,
    CHECK (expiration_date > effective_date)
);
CREATE INDEX ix_policy_number ON policy(policy_number);
CREATE INDEX ix_policy_fleet_status ON policy(fleet_id, status);

CREATE TABLE coverage_limit (
    coverage_id INTEGER PRIMARY KEY AUTOINCREMENT,
    policy_id INTEGER NOT NULL REFERENCES policy(policy_id) ON DELETE CASCADE,
    coverage_type TEXT NOT NULL,
    limit_amount DECIMAL(12,2) NOT NULL,
    deductible DECIMAL(12,2) NOT NULL DEFAULT 0
);
CREATE INDEX ix_coverage_policy ON coverage_limit(policy_id);

CREATE TABLE endorsement (
    endorsement_id INTEGER PRIMARY KEY AUTOINCREMENT,
    policy_id INTEGER NOT NULL REFERENCES policy(policy_id) ON DELETE CASCADE,
    type TEXT NOT NULL CHECK (type IN ('add_vehicle','remove_vehicle','add_driver','remove_driver','change_coverage')),
    effective_date DATE NOT NULL,
    reason TEXT,
    premium_change DECIMAL(12,2) NOT NULL DEFAULT 0
);
CREATE INDEX ix_endorsement_policy ON endorsement(policy_id);

CREATE TABLE claim (
    claim_id INTEGER PRIMARY KEY AUTOINCREMENT,
    claim_number TEXT NOT NULL UNIQUE,
    policy_id INTEGER NOT NULL REFERENCES policy(policy_id),
    vehicle_id INTEGER NOT NULL REFERENCES vehicle(vehicle_id),
    driver_id INTEGER REFERENCES driver(driver_id),
    loss_date DATE NOT NULL,
    report_date DATE NOT NULL,
    loss_type TEXT NOT NULL,
    cause_of_loss TEXT NOT NULL,
    estimated_loss_amount DECIMAL(12,2) NOT NULL CHECK (estimated_loss_amount > 0),
    original_estimated_loss_amount DECIMAL(12,2) NOT NULL,
    description TEXT,
    status TEXT NOT NULL DEFAULT 'Open',
    CHECK (report_date >= loss_date)
);
CREATE INDEX ix_claim_policy ON claim(policy_id);
CREATE INDEX ix_claim_number ON claim(claim_number);
```

### 6.3 Data Design Rationale
- **SQLite file** (`fleet_insurance.db`) with SQLAlchemy 2.0 ORM: matches BRD's explicit "local SQLite" requirement; `PRAGMA foreign_keys=ON` and `PRAGMA journal_mode=WAL` enabled at connection time for referential integrity and better read/write concurrency on a single file.
- **CHECK constraints** encode BU-1.1 (effective_date), BR-3.2/expiration (policy date order), BR-4.6 (report_date ≥ loss_date) at the data layer as a second line of defense behind Pydantic validation (defense in depth, not a replacement for service-layer rule evaluation which also needs to return business-meaningful error codes).
- **`original_estimated_loss_amount`** is set once at insert and never updated, satisfying BR-4.7's "retain the original estimate" while `estimated_loss_amount` is mutable.
- **Indexes** on `(fleet_id, status)` and `(policy_id, status)` support the two most frequent lookups: "active quotes for a fleet" and "active policy for an endorsement/claim".
- **Retention:** BRD OQ-05 (data retention) is unresolved; this TSD assumes indefinite retention for the local demo scope (A-08, new) — no purge job is implemented. Revisit if OQ-05 is answered.

## 7. API Design

All endpoints are synchronous JSON over HTTP, served by FastAPI, documented via auto-generated OpenAPI 3.1 at `/docs`. No authentication header is required (NFR-SEC-01); every request is processed as the single implicit role (A-05).

### 7.1 Fleet & Quote Endpoints (BR-1.x)

| Method | Path | Request | Response | Errors |
|---|---|---|---|---|
| POST | `/fleets` | `{name, business_type, num_vehicles, requested_effective_date}` | `201 Fleet` | `400` invalid effective date (BR-1.10) |
| POST | `/fleets/{fleet_id}/vehicles` | `{vin, type, usage_class, radius_of_operation, value}` | `201 Vehicle` | `409` duplicate VIN on fleet |
| POST | `/fleets/{fleet_id}/drivers` | `{name, date_of_birth, license_status, accident_count, lookback_years}` | `201 Driver` | `400` invalid DOB/accident_count |
| POST | `/quotes` | `{fleet_id, vehicle_ids[], driver_ids[]}` | `201 QuoteResult{status, total_premium, breakdown[]}` | `400` zero vehicles (BU-1.1) |
| GET | `/quotes/{quote_id}` | — | `200 Quote` (with per-vehicle breakdown) | `404` |
| POST | `/quotes/{quote_id}/bind` | — | `200 Quote(status=Bound)` | `409` not in Quoted/Referred-approved (BU-1.9) |
| POST | `/quotes/{quote_id}/decline` | `{reason}` | `200 Quote(status=Declined)` | `404` |

### 7.2 Underwriting Endpoints (BR-2.x) — primarily invoked internally, exposed for inspection/audit

| Method | Path | Request | Response | Errors |
|---|---|---|---|---|
| GET | `/vehicles/{vehicle_id}/classification` | — | `200 {risk_class, rule_version_id}` | `404` |
| GET | `/drivers/{driver_id}/eligibility` | — | `200 {eligibility_status, risk_score, rule_version_id}` | `404` |

### 7.3 Policy Endpoints (BR-3.x)

| Method | Path | Request | Response | Errors |
|---|---|---|---|---|
| POST | `/policies/{quote_id}/issue` | `{coverage_limits[]}` | `201 Policy` | `409` quote not Bound (BU-3.1); `422` coverage out of bounds (BU-3.2); `422` revalidation failed (BR-3.4) |
| GET | `/policies/{policy_id}` | — | `200 Policy` (with coverage, endorsements) | `404` |
| POST | `/policies/{policy_id}/endorsements` | `{type, vehicle_id?, driver_id?, coverage_limits?, reason}` | `201 Endorsement{premium_change}` | `409` policy Cancelled/Expired (BR-3.10); `422` ineligible add (BU-3.3); `422` coverage out of bounds (BR-3.7) |
| POST | `/policies/{policy_id}/cancel` | `{reason}` | `200 Policy(status=Cancelled)` | `404` |

### 7.4 Claims Endpoints (BR-4.x)

| Method | Path | Request | Response | Errors |
|---|---|---|---|---|
| POST | `/claims` | `{policy_number, loss_date, report_date, loss_type, cause_of_loss, vehicle_id, driver_id?, estimated_loss_amount, description}` | `201 Claim{claim_number, status=Open}` | `404` policy not found; `422` policy inactive (BU-4.1); `400` invalid dates (BU-4.3/BR-4.6); `422` vehicle/driver not on policy (BU-4.2) |
| GET | `/claims/{claim_id}` | — | `200 Claim` | `404` |
| PATCH | `/claims/{claim_id}` | `{estimated_loss_amount}` | `200 Claim` (original amount preserved, BR-4.7) | `404` |

### 7.5 API Conventions
- Validation errors return `422` with a Pydantic-generated `detail[]` array; business-rule violations (e.g., BU-3.1) return `409 Conflict` or `422 Unprocessable Entity` with a structured `{rule_id, message}` body so the frontend can show the exact BRD rule that blocked the action.
- All list endpoints (not shown individually) support `?skip=&limit=` pagination (default `limit=50`, matching NFR-PERF-01's 50-vehicle fleet scale).
- Dates are ISO-8601 (`YYYY-MM-DD`); money fields are decimal strings serialized with 2 decimal places to avoid floating-point premium drift.

---

## 8. Frontend Architecture (NFR-UX-01)

### 8.1 Structure
A single `index.html` loads `app.js` (vanilla ES modules) and `styles.css`. No build tool, no framework, no page reloads — four **view panels** (Quote, Underwriting Review, Policy/Endorsement, Claims/FNOL) are toggled via a top navigation bar using `display: none/block`, state held in a small in-memory JS object (`appState`) and re-fetched from the API on each view switch rather than cached long-term, keeping the client simple and avoiding stale-state bugs given there is no websocket/push channel.

### 8.2 View-to-API Mapping

| View | Primary Actions | Endpoints Used |
|---|---|---|
| Fleet & Quote | Create fleet, add vehicles/drivers, request quote, view premium breakdown, bind | `/fleets`, `/fleets/{id}/vehicles`, `/fleets/{id}/drivers`, `/quotes`, `/quotes/{id}/bind` |
| Underwriting Review | Inspect classification/eligibility results for Referred quotes | `/vehicles/{id}/classification`, `/drivers/{id}/eligibility` |
| Policy & Endorsement | Issue policy, add/remove vehicle or driver, change coverage, cancel | `/policies/{quote_id}/issue`, `/policies/{id}/endorsements`, `/policies/{id}/cancel` |
| Claims (FNOL) | Submit FNOL, view/update claim | `/claims`, `/claims/{id}` |

### 8.3 Client-Side Validation
Mirrors server checks for fast feedback (date ordering, required fields, non-negative amounts) but the server is the source of truth for every business rule (BU-1.1–BU-4.4) — the client never makes an accept/reject decision itself, consistent with NFR-DATA-01's determinism requirement living in one place (the Rating Engine).

---

## 9. Security & Data Protection

| Control | Design | BRD Link |
|---|---|---|
| Authentication | **None** — explicit design decision, not a gap (ADR-005) | NFR-SEC-01 |
| Authorization | Single implicit role; every endpoint reachable by any client of the deployed instance | A-05 |
| Transport | HTTP for local/trusted deployment; HTTPS via reverse proxy (e.g., Caddy/Nginx) recommended if ever exposed beyond localhost — documented as an operational constraint, not built in | NFR-SEC-01 |
| Input validation | Pydantic v2 schemas on every request body; SQL injection not applicable (parameterized SQLAlchemy ORM, no raw string SQL) | — |
| Data sensitivity | Driver name/DOB is the only PII; no SSN, payment, or health data collected — reduces exposure even without auth | A-06 |
| Secrets | None required — no API keys, no external credentials in this release | — |
| Audit trail | `RiskRuleVersion` + persisted risk_class/risk_score/rule_version_id give a rating audit trail (BR-2.7); endorsement history is immutable/append-only (BR-3.8) | NFR-DATA-01 |
| Deployment constraint | Documented in README: "run only on localhost or an internal trusted network; do not expose to the public internet without adding authentication" | NFR-SEC-01, Risk (BRD §14) |

## 10. Requirements Traceability

| Requirement | Summary | Addressed in | Design Element |
|---|---|---|---|
| BR-1.1–BR-1.3 | Fleet/vehicle/driver capture | §7.1 | `POST /fleets`, `/fleets/{id}/vehicles`, `/fleets/{id}/drivers` |
| BR-1.4 | Fleet eligibility before rating | §3.1, §4.1 | Rating Engine `check_fleet_eligibility` |
| BR-1.5 | Invoke classification/scoring before premium | §3.1 | Quote Service → Underwriting Service sequence |
| BR-1.6, BR-1.7 | Premium calc + breakdown display | §4.4 | Rating Engine `calculate_premium`, `QuoteResult.breakdown[]` |
| BR-1.8, BR-1.9 | Quote states, bind rule | §5.1 | Quote state diagram, `POST /quotes/{id}/bind` |
| BR-1.10 | Effective date validation | §6.2 | `quote.requested_effective_date >= created_date` CHECK |
| BR-2.1–BR-2.2 | Vehicle risk classification | §4.2 | Rating Engine VC-01..VC-04 rules |
| BR-2.3–BR-2.5 | Driver eligibility/scoring | §4.3 | Rating Engine DE-01..DE-04, DS-01 |
| BR-2.6 | Unsupported vehicle type/usage rejection | §4.1 FE-02 | Fleet eligibility rule |
| BR-2.7 | Rule-version traceability | §6.2 | `risk_rule_version` table + FK on vehicle/driver |
| BR-3.1–BR-3.4 | Issuance from Bound quote + re-validation | §3.2 | Policy issuance sequence |
| BR-3.3, BR-3.7 | Coverage-limit validation (issuance & endorsement) | §4.5 | Rating Engine `validate_coverage_limits` |
| BR-3.5–BR-3.9 | Endorsements + policy lifecycle | §5.2, §7.3 | `POST /policies/{id}/endorsements`, policy state diagram |
| BR-3.10 | No changes/claims on Cancelled/Expired | §5.2 | Policy status guard in Policy/Claims Service |
| BR-4.1–BR-4.6 | FNOL capture & validation | §3.3, §7.4 | Claims Service sequence, `POST /claims` |
| BR-4.7 | Loss amount update, original retained | §6.2 | `estimated_loss_amount` vs `original_estimated_loss_amount` columns |
| NFR-PERF-01 | ≤2s p95 quote rating, ≤50 vehicles | §11 | In-process rating (no network hop), SQLite indexes |
| NFR-AVAIL-01 | Local process, <10s start | §9 (Deployment) | Single Uvicorn process, no external dependency startup |
| NFR-DATA-01 | Deterministic, persisted decisions | §4, §6.2 | Versioned rule constants + stored rule_version_id |
| NFR-SEC-01 | No-auth, trusted-env only | §9 (Security) | ADR-005, documented deployment constraint |
| NFR-UX-01 | Single-page frontend | §8 | `index.html` single entry point |

## 11. Non-Functional Requirements — Targets & Mechanisms

| NFR | Target | Design Mechanism | Verification |
|---|---|---|---|
| NFR-PERF-01 | p95 ≤ 2s for quote rating, fleet ≤ 50 vehicles | In-process Rating Engine (no network/service hop); indexed SQLite queries on `(fleet_id)`; O(n) classification per vehicle/driver | Load test with 50-vehicle fleet, pytest-benchmark, assert p95 |
| NFR-AVAIL-01 | Process start-to-ready < 10s; no uptime SLA (local, non-production) | Single Uvicorn worker, SQLite file auto-created on first run (no migration wait) | Manual/CI timing of `uvicorn` startup to first successful `/health` |
| NFR-DATA-01 | 100% of rating/status decisions reproducible from stored inputs + rule version | `risk_rule_version` FK on every rated entity; pure functions in `rating_engine.py` (no hidden state/randomness) | Unit test: same input + rule_version → same output, run twice |
| NFR-SEC-01 | Documented local/trusted-use-only constraint; 0 auth bypass incidents (N/A — no auth exists) | README operational warning; no public deployment guidance provided | Manual review of deployment docs |
| NFR-UX-01 | Single `index.html`, no full-page reloads across the 4 capabilities | Client-side view toggling via `display` CSS, `fetch()`-based API calls | Manual UX walkthrough / Playwright click-through test |
| NFR-PERF-02 (new) | API p99 < 500ms for single-entity CRUD (fleet/vehicle/driver create, GET) | SQLite WAL mode, indexed PKs/FKs, no N+1 queries (SQLAlchemy eager loading on policy/claim reads) | pytest-benchmark per endpoint |
| NFR-CAP-01 (new) | Support ≥ 200 fleets, ≥ 2,000 vehicles, ≥ 5,000 quotes in the local SQLite file without degradation | SQLite handles multi-GB files comfortably at this row count; indexes keep lookups O(log n) | Seed script + query timing at target volume |

---

## 12. Deployment & Operations

### 12.1 Deployment Topology

```mermaid
flowchart TD
    subgraph host["Deployment Host (local machine / VM / container)"]
        subgraph proc["Single OS Process"]
            uv["Uvicorn ASGI Server"]
            app["FastAPI App (routers + services + rating engine)"]
        end
        file[("fleet_insurance.db (SQLite file, WAL mode)")]
        static["Static Files (index.html, app.js, styles.css)"]
    end
    browser(("Browser Client"))

    browser -->|"HTTP :8000"| uv
    uv --> app
    app -->|"file I/O"| file
    uv -->|"serves"| static

    subgraph optional["Optional Portability Layer"]
        docker["Docker Container (python:3.12-slim + uvicorn)"]
        volume[("Mounted Volume (persists .db file)")]
    end
    docker -.->|"same process model"| proc
    docker --> volume
```

### 12.2 Environments
A single environment (local/demo) is in scope. No dev/staging/prod split is implied by the BRD; the optional Docker image gives a path to any environment without code changes (`DATABASE_URL` env var defaults to `sqlite:///./fleet_insurance.db`).

### 12.3 Operations Runbook
- **Start:** `uvicorn app.main:app --host 0.0.0.0 --port 8000` (or `docker run -p 8000:8000 -v ./data:/app/data fleet-insurance`).
- **Backup/DR (lightweight):** SQLite is a single file — back up by copying `fleet_insurance.db` (use SQLite's `.backup` command or stop-the-process copy to avoid WAL-file inconsistency). **RPO: on-demand (manual copy before any risky operation); RTO: < 1 minute (restore file, restart process)** — appropriate for a local demo system per NFR-AVAIL-01; no automated continuous backup is implemented (documented limitation, Risk §13).
- **Schema changes:** Alembic migrations (paired with SQLAlchemy models) applied on startup in a future iteration; v1.0 ships with a bootstrap `create_all()` since there is no existing production data to migrate.
- **Logs:** stdout, structured (see §13 Observability).

---

## 13. Observability

### 13.1 Signals Table

| Signal | What is measured | Tool | SLI / SLO or threshold | Alert & action |
|---|---|---|---|---|
| Request latency (metric) | p50/p95/p99 response time per endpoint | OpenTelemetry SDK → stdout/OTLP exporter | p95 ≤ 2s on `/quotes` (NFR-PERF-01); p99 ≤ 500ms on CRUD endpoints (NFR-PERF-02) | Log WARN if p95 > 2s over last 50 requests; local demo has no paging, operator checks logs |
| Request rate & errors (golden signals) | req/s, 4xx rate, 5xx rate per router | OpenTelemetry metrics (counter) | 5xx rate < 1% of requests | Log ERROR entry on every 5xx with correlation ID |
| Saturation | SQLite connection pool utilization, open file handles | SQLAlchemy pool events → log | Pool exhaustion (0 available connections) | Log WARN, recommend increasing `pool_size` |
| Structured logs | Every request: timestamp, correlation_id, method, path, status, duration_ms, rule_ids_triggered | Python `structlog` → stdout (JSON lines) | 100% of requests logged with a correlation ID | N/A (demo scope; no central log sink configured) |
| PII masking | Driver name/DOB never logged in plaintext in request/response logs | Logging middleware redaction filter | 0 PII fields in logs | Code-review gate; unit test asserts redaction |
| Distributed tracing | End-to-end span per request: Router → Service → Rating Engine → Repository → SQLite | OpenTelemetry tracing, console/OTLP exporter | 100% of requests produce a complete trace (no orphan spans) | N/A — single process, traces aid local debugging only |
| Business decision audit | Every rating/eligibility/status decision with its `rule_version_id` | Persisted in DB (not just logs) — see §6 | 100% of decisions traceable to a rule version (NFR-DATA-01) | Data-integrity check: nightly script flags any rated entity with a NULL `rule_version_id` |

### 13.2 Dashboards & Runbook Hooks
- A local `/metrics` endpoint (Prometheus text format via `prometheus-fastapi-instrumentator`) exposes request counts, latency histograms, and in-flight requests — importable into any local Grafana instance if the operator wants a dashboard, though none is mandated for the demo scope.
- Each error log line includes a `rule_id` (e.g., `BU-3.1`, `BU-4.1`) wherever a business rule rejected the request, so an operator can map a log entry directly back to this TSD's Domain Rules (§4) without separate documentation lookup.
- Because NFR-AVAIL-01 states "no uptime SLA," no PagerDuty/on-call routing is configured; alerts are log-level only, consistent with the system's local/demo operating model.

---

## 14. Scalability & Capacity

### 14.1 Scaling Table

| Component | Scaling dimension | Strategy | Trigger & limits | Bottleneck & mitigation |
|---|---|---|---|---|
| FastAPI/Uvicorn process | Concurrent requests | Vertical (increase Uvicorn worker count via `--workers N`) | Single-worker default; raise to `N = CPU cores` if p95 > 2s under concurrent load | GIL-bound CPU work (rating calc) — mitigate by keeping Rating Engine O(n) per vehicle, not O(n²) |
| SQLite storage | Data volume, concurrent writers | Vertical only (SQLite is single-writer); WAL mode for concurrent readers | Degrades beyond ~100 concurrent writers or >10 GB file; NFR-CAP-01 targets 200 fleets / 2,000 vehicles / 5,000 quotes well under this | Single-writer lock serializes concurrent POSTs — mitigate by keeping write transactions short (no long-running business logic inside a DB transaction) |
| Rating Engine | Vehicles per quote | Horizontal within a request: independent per-vehicle classification (embarrassingly parallel in principle) | Linear O(n) for n ≤ 50 vehicles per NFR-PERF-01; beyond 50, consider `asyncio.gather` over vehicles | CPU-bound pure functions — no I/O to parallelize meaningfully at this scale |
| Static frontend assets | Concurrent browser clients | Served directly by Uvicorn (StaticFiles) — no CDN needed at local-demo scale | Fine up to tens of concurrent local clients; a reverse proxy (Nginx) can take over static serving if scaled beyond single-host demo | N/A at target scale |

### 14.2 Capacity Estimates
- **Peak load target:** 10 concurrent users submitting quotes/endorsements/claims (reasonable for a demo/small-team tool) — well within a single Uvicorn worker's synchronous request-handling capacity given sub-2-second rating.
- **Data growth:** at 200 fleets × ~10 vehicles × ~10 drivers average, plus 5,000 quotes and their line items, the SQLite file is estimated at **under 200 MB/year** — SQLite comfortably handles multi-GB files, so no re-architecture is needed within the BRD's demo scope.
- **Statelessness:** the FastAPI app itself holds no in-memory session state between requests (all state is in SQLite), so if ever scaled to multiple processes behind a load balancer, only the single SQLite file would need to move to a shared network store (e.g., PostgreSQL) — flagged as a future migration path, not built now (ADR-002 trade-off).
- **Load-test target:** 50-vehicle fleet quote rating completes with p95 ≤ 2s and p99 ≤ 3s under 10 concurrent requests (verified via `pytest-benchmark` + `locust` smoke test before release).

---

## 15. Module Dependencies

### 15.1 Dependency Table

| Module | Responsibility | Depends on (internal modules) | External dependencies | Type | Failure impact & fallback |
|---|---|---|---|---|---|
| Quote Router | HTTP contract for §7.1 endpoints | Quote Service | FastAPI, Pydantic | sync (REST) | Request fails with 4xx/5xx; no cascading impact (stateless router) |
| Underwriting Router | HTTP contract for §7.2 endpoints | Underwriting Service | FastAPI, Pydantic | sync (REST) | Same as above |
| Policy Router | HTTP contract for §7.3 endpoints | Policy Service | FastAPI, Pydantic | sync (REST) | Same as above |
| Claims Router | HTTP contract for §7.4 endpoints | Claims Service | FastAPI, Pydantic | sync (REST) | Same as above |
| Quote Service | Orchestrates fleet/vehicle/driver creation, quote lifecycle | Underwriting Service, Rating Engine, Repository Layer | — | sync (in-process) | If Rating Engine raises, Quote Service returns 422 and rolls back the DB transaction (no partial quote state) |
| Underwriting Service | Classification/eligibility orchestration | Rating Engine, Repository Layer | — | sync (in-process) | Same rollback pattern |
| Policy Service | Issuance, endorsement, lifecycle management | Underwriting Service, Rating Engine, Repository Layer | — | sync (in-process) | Same rollback pattern |
| Claims Service | FNOL validation, claim registration | Policy Service, Repository Layer | — | sync (in-process) | Same rollback pattern |
| Rating Engine | Pure rule evaluation: eligibility, classification, scoring, premium, coverage bounds | Repository Layer (read-only, for `risk_rule_version` lookup) | — | library (pure functions) | Stateless — a bug here is caught by unit tests before it reaches any service; no runtime cascading failure beyond the single request |
| Repository Layer | CRUD + transaction management for all 10 entities | — | SQLAlchemy 2.0 | data (SQL) | DB-level failure (file lock, disk full) surfaces as 500 to the caller; SQLite WAL mode minimizes lock contention |
| SQLite Storage | Durable persistence | — | SQLite 3 engine | data (file) | Single point of failure by design (local demo scope); mitigated by manual backup (§12.3) |
| Single-Page Web UI | All 4 capability views | (consumes all 4 Routers over HTTP) | Browser Fetch API | sync (REST) | Client-only failure; does not affect server state |

### 15.2 Module Dependency Graph

```mermaid
flowchart LR
    subgraph api["API Layer"]
        qr["Quote Router"]
        ur["Underwriting Router"]
        pr["Policy Router"]
        cr["Claims Router"]
    end
    subgraph domain["Domain / Service Layer"]
        qs["Quote Service"]
        us["Underwriting Service"]
        ps["Policy Service"]
        cs["Claims Service"]
        re["Rating Engine"]
    end
    subgraph infra["Infrastructure"]
        repo["Repository Layer"]
        db[("SQLite")]
    end

    qr -->|"sync"| qs
    ur -->|"sync"| us
    pr -->|"sync"| ps
    cr -->|"sync"| cs

    qs -->|"sync"| us
    qs -->|"sync"| re
    us -->|"sync"| re
    ps -->|"sync"| us
    ps -->|"sync"| re
    cs -->|"sync"| ps

    qs -->|"data"| repo
    us -->|"data"| repo
    ps -->|"data"| repo
    cs -->|"data"| repo
    repo -->|"data"| db
```

No cyclic dependencies: `Quote Service → Underwriting Service → Rating Engine` and `Policy Service → Underwriting Service → Rating Engine` both flow one-way; `Claims Service → Policy Service` is one-way (Policy Service never calls back into Claims Service). Every module in the §2.1 architecture diagram appears here.

---

## 16. Architecture Decision Records

### ADR-001: Modular Monolith over Microservices
- **Status:** Accepted
- **Date:** 2026-12-03
- **Context:** BRD mandates a single, self-contained, locally runnable application with no external services (OBJ-05, NFR-AVAIL-01); 4 capabilities with tight data coupling (quote → policy → claim all reference the same fleet/vehicle/driver entities).
- **Decision:** Build one FastAPI process with a layered architecture (router → service → Rating Engine → repository) rather than separate deployable services per capability.
- **Options considered:** Microservices per capability — pros: independent scaling/deployment; cons: requires a network layer, service discovery, and distributed transactions the BRD explicitly excludes, massive overkill for demo scale. Modular monolith — pros: matches BRD's single-process requirement, simpler transactions, easier local run; cons: all capabilities share fate (one process crash affects all).
- **Consequences:** Simple deployment and fast local startup (<10s, NFR-AVAIL-01); shared SQLite transaction scope makes cross-capability consistency (e.g., quote→policy) trivial; trade-off is no independent scaling per capability, acceptable at demo scale.
- **Related:** §2 System Architecture, §15 Module Dependencies.

### ADR-002: SQLite via SQLAlchemy ORM over a Managed Database
- **Status:** Accepted
- **Date:** 2026-12-03
- **Context:** BRD explicitly requires local SQLite with no external services; downstream maintainability still matters (BR-2.7 traceability, potential future migration).
- **Decision:** Use SQLite accessed exclusively through SQLAlchemy 2.0 declarative models, never raw SQL strings.
- **Options considered:** Raw `sqlite3` module — pros: zero dependencies; cons: no migration path, manual SQL injection risk, harder to maintain 10-entity schema. SQLAlchemy ORM over SQLite — pros: portable to PostgreSQL later via a connection-string change only, type-safe models, Alembic-ready; cons: slightly more setup than raw `sqlite3`.
- **Consequences:** Clean migration path if the demo ever needs a shared/concurrent-write database; ORM overhead is negligible at the target data volumes (§14.2).
- **Related:** §6 Data Design, §14 Scalability.

### ADR-003: Centralized Versioned Rating Engine
- **Status:** Accepted
- **Date:** 2026-12-03
- **Context:** BR-2.7 requires every historical rating decision to be traceable to the rule version used; BU-2.5, BR-3.6, BR-3.7 require the identical eligibility/classification/coverage rules to run both at initial quoting and at policy endorsement — duplicating this logic per endpoint would create drift risk.
- **Decision:** Implement all eligibility, classification, scoring, premium, and coverage-bound logic as pure, stateless functions in one `rating_engine.py` module, with rule constants stored in a versioned `rating_rules.py` keyed by `RiskRuleVersion.version_id`.
- **Options considered:** Rule logic embedded per-endpoint — pros: simplest initial code; cons: BU-2.5 reuse across Quote/Policy would require copy-paste, violating DRY and risking divergence over time. Centralized Rating Engine (chosen) — pros: single source of truth, deterministic (NFR-DATA-01), easy to unit-test in isolation; cons: an extra abstraction layer for a small app.
- **Consequences:** Positive: every rating path (quote creation, policy issuance, endorsement) is provably consistent; historical premiums are reproducible from stored `rule_version_id`. Negative: requires discipline to route all new rule changes through this one module. Follow-up: Pricing/Actuarial Analyst to confirm BRD OQ-02/OQ-04 numeric thresholds and update `rating_rules.py` as a new versioned entry (never mutate an existing version in place).
- **Related:** §4 Domain Rules & Rating Engine, §6.2 `risk_rule_version` table.

### ADR-004: Vanilla Single-Page Frontend (No SPA Framework)
- **Status:** Accepted
- **Date:** 2026-12-03
- **Context:** NFR-UX-01 requires one HTML entry point covering all 4 capabilities with no page-reload navigation; BRD gives no indication of a build pipeline or Node tooling.
- **Decision:** Use plain HTML/CSS/vanilla JavaScript (ES modules) with `fetch()`, toggling view panels via CSS `display`, instead of React/Vue/Angular.
- **Options considered:** React SPA — pros: component reuse, strong ecosystem; cons: requires a Node build step, bundler, and additional dependencies the BRD never asked for, conflicting with the "self-contained" demo intent. Vanilla JS (chosen) — pros: zero build step, runs by opening `index.html` served directly by FastAPI's `StaticFiles`; cons: more manual DOM management for a 4-view app, acceptable at this scale.
- **Consequences:** Faster setup and fewer moving parts; trade-off is more verbose DOM-manipulation code than a framework would provide, acceptable given only 4 views.
- **Related:** §8 Frontend Architecture.

### ADR-005: No Authentication (By Design)
- **Status:** Accepted
- **Date:** 2026-12-03
- **Context:** BRD explicitly states "no authentication" (NFR-SEC-01) and scopes the application for local/trusted-environment demonstration only (A-05).
- **Decision:** Implement zero authentication/authorization; every endpoint is open to any caller that can reach the process.
- **Options considered:** Basic auth / API key — pros: minimal security baseline; cons: directly contradicts the explicit BRD requirement and adds complexity the user did not ask for. No auth (chosen) — pros: matches BRD exactly, simplest implementation; cons: unsuitable for any multi-user or internet-facing deployment, which is explicitly out of scope.
- **Consequences:** Positive: matches BRD precisely, zero added complexity. Negative: a hard operational constraint must be documented and enforced by deployment practice, not code (§9 Security, §12.3 Runbook). Follow-up: if this application is ever promoted beyond local/demo use, authentication must be added before deployment — captured as a BRD risk, not re-litigated here.
- **Related:** §9 Security & Data Protection, BRD §14 Risks.

### ADR-006: Defense-in-Depth Validation (Pydantic + DB CHECK Constraints)
- **Status:** Accepted
- **Date:** 2026-12-03
- **Context:** Several BRD rules are simple data-integrity constraints (BU-1.1 effective date, BR-4.6 report/loss date order) rather than complex business logic, but NFR-DATA-01 requires decisions to always be consistent even if a future caller bypasses the service layer (e.g., a script interacting with the DB directly).
- **Decision:** Encode simple temporal/value constraints both in Pydantic request schemas (for friendly API error messages) and as SQLite `CHECK` constraints (for data-layer integrity), while complex multi-table business rules (BU-1.2, BU-3.1, BU-4.1) remain exclusively in the Rating/Service layer where they can return structured `{rule_id, message}` errors.
- **Options considered:** Validation only in Pydantic — pros: simplest; cons: no protection if data is written outside the API. Validation only in DB — pros: airtight; cons: unfriendly generic SQL errors returned to API clients. Both (chosen) — pros: friendly errors at the API, guaranteed integrity at the data layer; cons: minor duplication of simple rules only.
- **Consequences:** Positive: no invalid temporal data can ever persist, even from a bug in service code. Negative: two places to update if a simple constraint changes (acceptable — these are stable, rarely-changing rules, unlike the versioned Rating Engine rules in ADR-003).
- **Related:** §6.2 SQLite DDL, §4 Domain Rules.

---

## 17. Risks, Assumptions and Open Items

### 17.1 Risks (carried forward and extended from BRD §14)

| Risk | Category | Impact | Likelihood | Mitigation |
|---|---|---|---|---|
| Rating thresholds (age, accidents, radius, coverage limits) are assumptions (A-01–A-04), not confirmed by Pricing/Actuarial | Business | Premiums/eligibility may not reflect real underwriting appetite | High | Thresholds isolated in versioned `rating_rules.py` (ADR-003) — a single, low-risk change once OQ-02/OQ-04 are answered, no code restructuring needed |
| No authentication exposes all data to any user reaching the process | Technical/Operational | Data exposure if deployed outside local/trusted network | Medium | ADR-005 documents the constraint; README explicitly warns against public exposure |
| SQLite single-writer lock could serialize concurrent endorsement/claim writes under load | Technical | Increased latency under concurrent write bursts | Low (demo-scale concurrency ≤10 users) | WAL mode + short transactions (§14.1); migration path to PostgreSQL documented if ever needed |
| No automated backup — data loss possible if the `.db` file is corrupted or deleted | Operational | Loss of all fleets/quotes/policies/claims | Low-Medium | Manual backup runbook (§12.3); acceptable for demo scope per NFR-AVAIL-01 |
| Claims scope ends at registration (`Open` status only), per BRD | Business (inherited) | Stakeholders expecting full claims handling may be misaligned | Medium | Confirmed out of scope in BRD §5; this TSD implements registration only, no code path invites scope creep |

### 17.2 Assumptions (TSD-level, in addition to BRD §12 A-01–A-07)

| ID | Assumption | Basis |
|---|---|---|
| A-08 | Data retention is indefinite for this release (no purge job); revisit once BRD OQ-05 is answered. | No retention policy specified; safe default for a local demo |
| A-09 | A single Uvicorn worker is sufficient for the target load (≤10 concurrent users); multi-worker scaling is a documented option, not built by default. | BRD gives no concurrent-user target; NFR-AVAIL-01 implies small-scale local use |
| A-10 | `policy_number` and `claim_number` are generated as prefixed sequential identifiers (e.g., `POL-000123`, `CLM-000456`) rather than UUIDs, for human readability in the demo UI. | BRD requires uniqueness (BR-3.2, BR-4.4) but does not specify format |

### 17.3 Open Items Inherited from BRD (unchanged — Architect does not resolve business questions)
OQ-01 (re-rating horizon), OQ-02 (exact rating thresholds), OQ-03 (referral approval workflow), OQ-04 (coverage limit bounds), OQ-05 (retention period), OQ-06 (performance SLA) remain owned by the Pricing/Actuarial Analyst and Product Owner per BRD §15; this TSD's design is structured (versioned rule tables, configurable constants) so that resolving them requires only a data/config change, not a redesign.

---

## 18. Glossary
See BRD §10 for the authoritative business glossary (FNOL, radius of operation, endorsement, combined single limit, bound quote, risk class/tier). Additional technical terms used in this TSD:

| Term | Definition |
|---|---|
| Rating Engine | The pure, stateless module (`rating_engine.py`) implementing every eligibility, classification, scoring, premium, and coverage-bound rule in §4 |
| Modular monolith | A single deployable process internally organized into clearly separated layers/modules (routers, services, Rating Engine, repositories) without network boundaries between them |
| Rule version | A row in `risk_rule_version` identifying the specific set of rating constants used to produce a given classification/score/premium, enabling reproducibility (NFR-DATA-01) |
| WAL mode | SQLite's Write-Ahead Logging journal mode, improving concurrent read performance while writes remain serialized |

## 19. References

| Document | Use |
|---|---|
| BA-dynamic-agent/BRD.md | Primary source of truth for all functional (BR-x.x), business rule (BU-x.x), and non-functional (NFR-x) requirements implemented by this TSD |
| FastAPI / Pydantic v2 documentation | Backend framework and validation library conventions applied in §7 API Design |
| SQLAlchemy 2.0 documentation | ORM patterns applied in §6 Data Design |
| SQLite documentation (WAL mode, `.backup`) | Storage engine behavior referenced in §6.3, §12.3, §14.1 |

---
**End of Technical Specification Document.**
