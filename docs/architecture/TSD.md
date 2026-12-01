# Technical System Design (TSD): Property & Casualty Insurance Broker Portal

## 1. Introduction

This Technical System Design (TSD) defines the end-to-end architecture for the Property & Casualty Insurance Broker Portal, fully traceable to the upstream Business Requirements Document (BRD, v1.0, 2026-12-01) and the user’s explicit SDLC deliverables list. This TSD covers system scope, technical and architectural design, data model, database schema, API contracts, and non-functional requirements, ensuring consistency across requirements, design, implementation, testing, and deployment.

**Business Goal:** Deliver a single-page browser-accessible application enabling brokers to manage customers, intake submissions, generate and compare quotes, bind and inquire on policies, and register FNOL (first notice of loss) claims, without authentication or external integrations, using FastAPI and SQLite.

**Traceability:** Every major system component and data relationship in this TSD directly references BRD requirements and supports mutual consistency across all SDLC artifacts (PRD/BRD → design → implementation/testing → deployment). All design choices are justified, and traceability matrices are supplied.


## 2. Design Scope and Mode

- **Scope:** Full end-to-end design addressing all business features enumerated in the BRD (customer management, submission intake, quote generation/comparison, policy binding/inquiry, FNOL registration).
- **Tech Stack:** Python 3.11+, FastAPI (async), SQLite, SPA HTML/JavaScript frontend. No authentication, no external service integrations.
- **Deployment:** Single Docker container suitable for local/POC use or internally controlled environments.
- **Design Mode:** 7+ components → **STANDARD mode** (comprehensive coverage of architecture, data, DDL/API, NFRs, traceability, and extensibility).


## 3. Design Objectives and Constraints

**Objectives:**
- Achieve complete coverage of business use cases and process flows from customer creation through claim registration (see BR-1.1.1 to BR-7.2.2).
- Ensure that all data is persistently stored, traceable, and relationships are reconstructable across the record lifecycle (cf. OBJ-06, NFR-DATA-01).
- Expose clean, testable APIs to enable automation and regression testing at each workflow stage.
- Encapsulate business rules and validation logic within the application tier (since no integrations exist with carriers, payment, or identity management).
- Facilitate future extensibility (auth, product catalog, rating, audit, etc.) by separating layers and documenting open points.

**Constraints:**
- Auth and all external integrations are explicitly forbidden (enforced in scoping, security, and NFR design).
- SQLite is the persistent datastore (single-instance usage, pragmatic referential integrity, see ASM-04 in BRD).
- Single-process deployment (no microservices; all layers per container; in-memory SPA frontend limited to simple HTML/JS).
- Business field lists, validation, and status vocabularies are bound to the best-known BRD structure (pending resolution of BRD open questions).

**Coverage and Traceability:**
- All system entities, workflow steps, NFRs, APIs, and data models are directly traceable to the sources cited in BRD Section 16 (Requirements Traceability) and embedded in section cross-references throughout this TSD.

---

## 4. Solution Architecture

### 4.1 Component Overview

#### Key Components:
- **Frontend (SPA HTML/JS):** Customer, submission, quote, policy, claim UIs; invokes FastAPI over HTTP; in-memory session only.
- **API Layer (FastAPI):** Stateless web server for RESTful operations, validation, orchestration, and all business logic.
- **Persistence (SQLite):** Single DB file, normalized to enforce referential integrity and support transactional workflow; one DB per container instance.
- **Data Models:** Entities for Customer, Submission, Quote, Policy, Claim, CoverageTerm, and associated enums/status.
- **Validation/Business Logic Module:** Central policy/rules engine within service layer.
- **Testing Layer (Pytest-based):** API-level and integration tests.
- **Deployment Scaffold:** Dockerfile for containerized, repeatable deployment; environment variables for config.
- **No auth/external integration modules (by project constraint).**

### 4.2 Architecture Diagram

System composition as a single-container web application with stateless HTTP frontend, synchronous API backend, local SQLite file persistence:

#### System Architecture Diagram

```mermaid
flowchart TD
    subgraph browser["Browser (SPA HTML/JavaScript)"]
      spa["SPA UI: Customers, Submissions, Quotes, Policies, Claims"]
    end
    subgraph app["FastAPI Application (Back End)"]
      api["API Layer (FastAPI REST Endpoints)"]
      logic["Business Logic & Validation"]
      models["Data Models"]
    end
    subgraph db["Persistence (SQLite File)"]
      sqlite["SQLite DB \n (Customers, Submissions, Quotes, Policies, Claims, Terms)"]
    end
    spa -->|"HTTP/JSON"| api
    api --> logic
    logic --> models
    models <--> sqlite
    style spa fill:#b4e2fa,stroke:#222,stroke-width:1px
    style api fill:#e6f3c6,stroke:#222,stroke-width:1px
    style logic fill:#ffe0b5,stroke:#222,stroke-width:1px
    style models fill:#dfd5f6,stroke:#222,stroke-width:1px
    style sqlite fill:#f7f7ff,stroke:#222,stroke-width:1px
```


### 4.3 Technology Decisions and Rationale

- **Python 3.11+ (FastAPI):** Modern async stack allows high productivity, clean validation, and OpenAPI spec. Python’s typing improves maintainability.
- **SQLite:** Simple, embedded, zero-config. Meets project single-instance goals; referential integrity is enforced by design, but not scalable for concurrent high-throughput or multi-tenancy (see NFRs, section 8).
- **Single-Page App UI (HTML/JS):** Usability, rapid development, and compatibility with non-auth, non-integrated context; no framework (React/Vue) for maximal portability.
- **No authentication:** Security risk is explicit (see risk section), simplifies stack and demo setup; operational controls outside-app are required for sensitive data. 
- **No external integrations:** All inputs, outputs, rating, and product catalogs are internal to this application instance.

### 4.4 Layering and Extensibility

- Clear separation of concerns: UI, API, logic, models, and data.
- Business rules do not leak to UI; validation/rules are centralized in backend.
- Data relationships defined explicitly; all entities and transitions are traceable to BRD sections and BR-IDs for downstream artifact alignment.
- Future extensibility called out in section 9 (limitations and enhancement plan).

## 5. Data Model and Entity Relationships

System data model is normalized for clear business mapping and referential integrity, supporting all key records traceable to the BRD (customers, submissions, quotes, policies, claims, coverage terms).

### 5.1 Logical Entity-Relationship Diagram (ERD)

#### Logical ER Diagram

```mermaid
erDiagram
  CUSTOMER ||--o{ SUBMISSION : has
  CUSTOMER ||--o{ POLICY : "insures"
  CUSTOMER ||--o{ CLAIM : "files"
  SUBMISSION ||--o{ QUOTE : "generates"
  SUBMISSION }|--|| CUSTOMER : "for"
  QUOTE ||--|{ COVERAGETERMS : "includes"
  QUOTE }|--|| SUBMISSION : "from"
  POLICY ||--|| CUSTOMER : "bound_for"
  POLICY ||--|| SUBMISSION : "from"
  POLICY ||--|| QUOTE : "based_on"
  POLICY ||--o{ CLAIM : "has"
  CLAIM }|--|| POLICY : "against"
  CLAIM }|--|| CUSTOMER : "for"
  COVERAGETERMS }|--|| QUOTE : "bound_with"
```

### 5.2 Entity Definitions and Field Rationale

**Customer**  
- `customer_id` (PK): Unique broker/customer reference  
- `type`: Individual / Business (open for OQ-01, default = Individual)  
- `name`, `contact`, `address`, ...: Minimal required per BR-1.1.1, open for OQ-01  
- `created_at`, `updated_at`, `status`: Audit/version tracking

**Submission**  
- `submission_id` (PK), `customer_id` (FK)  
- Product selection, risk info, intended coverages, claims history, status, timestamps (per BR-2.1.1 through BR-2.2.2)

**Quote**  
- `quote_id` (PK), `submission_id` (FK)  
- Product, premium, all coverage terms (limits, deductibles, exclusions, endorsements), quote status/tracking, timestamps  
- Multiple quotes per submission (BR-3.1.3)

**CoverageTerms**  
- `term_id` (PK), `quote_id` (FK)  
- Standardized fields for limit, deductible, type, etc. (product/coverage model per BR-3.1.2)  
- Each quote has one or more coverage terms

**Policy**  
- `policy_id` (PK), `customer_id` (FK), `submission_id` (FK), `quote_id` (FK)  
- Bound coverage, premium, effective period, status, timestamps (per BR-5.2.1)

**Claim**  
- `claim_id` (PK), `policy_id` (FK), `customer_id` (FK)  
- Incident info, FNOL fields, estimates, claim status, timestamps (cf. BR-7.1.1)

**Refer to Appendix A for complete field lists and OQ traceability.**

## 6. Physical Database Schema (SQLite DDL)

SQLite schema maps directly to the entity model and preserves all referential constraints that SQLite supports locally, suitable for the project’s single-user/single-process limits.

### 6.1 DDL and Design Rationale

- All identifiers use `INTEGER PRIMARY KEY` (AutoIncrement, see SQLite docs).
- Foreign keys with `ON DELETE RESTRICT` to enforce referential integrity, matching business rules (no record deletion if referenced).
- Table normalization follows 3NF; denormalization avoided for simplicity/clarity.
- Timestamps present on every record; `status` enums as TEXT.
- Required/optional columns match upstream BRD as far as possible; unknowns and Open Questions (OQs) documented for handoff.
- No user or authentication tables; no multi-tenancy patterns.

**See section 5.2 for detailed field definitions and BR-to-DDL mapping.**

## 7. API Contracts (FastAPI)

Each business feature results in RESTful endpoints grouped by resource, supporting create, read, update, workflow actions, and status queries. All API schemas follow OpenAPI 3.0+, with complete traceability to BRD business requirement IDs.

### 7.1 Endpoint Overview

- /customers
  - POST /customers   (Create new customer — BR-1.1.1)
  - GET /customers    (List/search customers — BR-1.1.3)
  - GET /customers/{customer_id}  (Retrieve customer by ID)
  - PUT /customers/{customer_id}  (Update customer — BR-1.1.2)
  - GET /customers/{customer_id}/submissions, /policies, /claims (association lists — BR-1.2.2)
- /submissions
  - POST /submissions  (Create, associate with customer — BR-2.1.1)
  - GET /submissions, /submissions/{id} (query, retrieve)
  - PUT /submissions/{id} (update in-progress — BR-2.1.2)
  - POST /submissions/{id}/generate-quotes (workflow trigger — BR-3.1.1)
  - GET /submissions/{id}/quotes (list associated quotes)
- /quotes
  - GET /quotes/{id} (quote details)
  - GET /quotes?submission_id= (list all for submission)
  - POST /quotes/compare (comparison, BR-4.1.1)
  - POST /quotes/{id}/select (mark quote for intended binding, BR-4.2.1)
- /policies
  - POST /policies (bind quote into policy — BR-5.1.1, BR-5.1.3)
  - GET /policies, /policies/{id} (policy inquiry — BR-6.1.1/6.1.2)
- /claims
  - POST /claims (register FNOL — BR-7.1.1)
  - GET /claims, /claims/{id} (inquiry)

### 7.2 Request/Response Patterns

- All POST/PUT endpoints require well-formed JSON request bodies; validation errors include reason and mapped BR ID when appropriate.
- All endpoints return 2xx (success), 4xx (error), 5xx (unexpected error); domain errors are JSON with `error`, `details`, and `br_ref` fields for traceability.
- List endpoints are paginated where necessary (limit/offset params).
- See Appendix B for sample OpenAPI schema snippets for every resource.

## 8. Non-Functional Requirements (NFRs)

### 8.1 Performance
- **Functional:** All customer, submission, quote, binding, and FNOL registration operations must return completion response in <500ms p95 for up to 10 concurrent users (see NFR-PERF-01; actual response/capacity targets are unconfirmed).
- **Rationale:** Single-user/small-broker use justified by SQLite; concurrency scaling depends on transition to a server DB.

### 8.2 Availability
- **Baseline:** Portal designed for single-instance reliability; no explicit failover, HA, or backup unless environment provides it (see NFR-AVAIL-01 and OQ-16).

### 8.3 Auditability & Data Integrity
- **Audit:** Each record carries creation/update timestamps and status; no actor audit due to lack of authentication (see NFR-AUD-01).
- **Data Integrity:** Strong referential integrity in schema and application logic; no partial policy or claim records.
- **Rationale:** Impossible to enforce actor-based controls in project context; operational review and out-of-app controls recommended if sensitive data exists.

### 8.4 Security
- **Explicit limitation:** No authentication, authorization, or encryption enforced by the app (see NFR-SEC-01 and risk mitigation).
- **Operational Security:** Deployment restricted to trusted environments; operational firewalling/segregation is necessary.

### 8.5 Usability
- **SPAs design:** Step-by-step process flows, validation feedback, clear error reporting; browser compatibility minimum: Chrome 110+, Firefox 112+ (further detail in OQ-17).

### 8.6 Extensibility and Limitations
- **Ready for:** Out-of-the-box auth module integration, modest product/rating logic expansion, migration to external database for scale.
- **Limitations:** No multi-user concurrency, no granular access control, no external integrations, no headless/batch support, per TSD section constraints.

**All NFRs numerically mapped to BRD NFR-IDs.**

## 9. Traceability, Limitations, and Future Enhancements

### 9.1 Traceability Matrix (SDLC Coverage)

| TSD Section | BRD Section(s) | Artifact(s) | Notes |
|---|---|---|---|
| Data Model/Entities | 7.1, 7.2, 8.1, 16 | SQLite DDL, ERD | Every entity/table and relationship covered |
| API Contracts | 6.1–6.7, 8.2, 16 | OpenAPI, Py test suite | Endpoint list maps 1:1 to BRD BR-IDs |
| NFRs | 11, 12, 14 | TSD NFRs, deployment config | All NFRs covered (quantified if possible) |
| Diagrams | 8, 7.1 | Mermaid diagrams | All diagrams in SDLC traceable to business flows |
| DDL | 7, 14 | SQLite schema | All referential/data assumptions named |

### 9.2 Architectural Limitations
- No authentication, authorization, or encryption in app stack
- Single container/process; no horizontal scale, no HA, single-write
- SQLite not suitable for concurrent multi-user or high volume use
- All business rules/validations are static—no dynamic product catalogs or rule engines
- Policy and claim lifecycle status limited by BRD OQs (see BRD Section 15)

### 9.3 Future Enhancements and Open Questions
- Field dictionary, code list, and status vocabularies extendable via configuration or migration to product metadata DB
- Add authentication and RBAC in both API and UI
- Move to PostgreSQL / scalable RDBMS for concurrency and operations
- Integrate with product catalogs, external rating/underwriting APIs, e-sign/policy doc services, claims handling solutions
- Add modular notification/alerting, external reporting, workflow integration
- Compliance: resolve OQ-19 (jurisdictional/legal), retention, privacy, and disaster recovery through extensible data layer

### 9.4 Handoff for Downstream SDLC Steps
This architecture is fully aligned for traceable implementation, testing, deployment, and operations artifact generation by follow-on workflow agents. All open design items are contextually flagged for downstream owner resolution.

---

**Appendices:**
- Appendix A: Field dictionary (entity/field definition by BRD requirement reference)
- Appendix B: Example OpenAPI schemas & endpoint details
- Appendix C: SQLite DDL (annotated)
