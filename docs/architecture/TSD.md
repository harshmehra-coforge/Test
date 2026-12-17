# Technical System Design (TSD): Cyber Liability Insurance Web Application

---

## 1. Solution Overview & Assumptions

The Cyber Liability Insurance web application enables small businesses, insurance agents, and claims handlers to search policies, register cyber claims, automate adjuster assignment, support loss examination, and deliver operational/financial reporting. Aligned with the BRD and requirements:

- **Stack:** Python 3.11+, FastAPI (async API), SQLite (embedded DB), HTML/JS SPA frontend
- **Features:** Policy search, claims registration, automated adjuster assignment, examination, reporting
- **Constraints:** No authentication, no external integrations, basic required field validation

### Assumptions
- A-01: SQLite suffices for all data requirements; concurrent write contention is minimal due to low volume.
- A-02: Adjuster assignment is a simple rule-based algorithm (geographic/underwriting criteria, no ML).
- A-03: The SPA frontend does not require SSR, only API consumption via fetch/AJAX.
- A-04: Reports are generated synchronously; batch workloads are manageable in-memory.
- A-05: Policy/claim/adjuster entities fit easily within SQLite schema limits; <50k records; non-sensitive PII is masked as required.


---

## 2. System Architecture & Deployment Model

The solution is deployed as a self-contained web application with an API backend and SPA frontend, suitable for single-node hosting or containerization. No external dependencies; infrastructure is minimal.

### Architecture Diagram

```mermaid
flowchart TD
    subgraph webapp["Cyber Liability Insurance Web App"]
        spa["SPA Frontend (HTML/JS)"]
        api["FastAPI Backend (Python 3.11+)"]
        db["SQLite Database"]
        logic["Adjuster Assignment Logic"]
        reporting["Reporting Engine"]
    end
    spa -- "REST API Calls" --> api
    api -- "CRUD, Query" --> db
    api -- "Rule Evaluation" --> logic
    api -- "Report Generation" --> reporting
    reporting -- "Read Data" --> db
    logic -- "Read Policies/Claims" --> db
```

### Deployment
- **Single-node:** All components deployed together, suitable for VPS, container, or on-premises.
- **SPA:** Served as static assets, communicates via REST API endpoints.
- **SQLite:** Bundled file DB; no external DBMS or streaming required.
- **Stateless API:** All business and claims logic invoked by frontend/API calls; adjuster logic calculated on demand.


---

## 3. Component & Module Design

### Main Components
- **SPA Frontend:** Policy browse/search, claim registration, status views, reporting dashboards
- **FastAPI Backend:** REST API for policy, claim, adjuster, and report entities; validation and business logic
- **SQLite Database:** Persistent storage for policies, claims, adjusters; schema tuned to requirements
- **Adjuster Assignment Logic:** Rule-driven module for qualifying and assigning adjusters per claim
- **Reporting Engine:** Functions for batch/synchronous reporting (status, exposure, assignments)

### Module Responsibilities
- **Policy Module:** CRUD, search, coverage verification
- **Claim Module:** FNOL, eligible claim validation, status tracking
- **Adjuster Module:** Assignment logic, performance metrics
- **Reporting Module:** Operational, management reporting, batch exports
- **Error Handling Module:** User feedback, rejection display, business rule enforcement

---

## 4. API Specification

### Endpoints Overview
- `GET /policies`: Search/browse policies (filter by number, business name)
- `GET /policies/{policy_id}`: Retrieve full policy details
- `POST /claims`: Register new claim (required fields)
- `GET /claims/{claim_id}`: Get claim details/status
- `PUT /claims/{claim_id}`: Update claim status, examination, adjudication
- `GET /reports/operations`: Generate operational report (claims, adjusters, statuses)
- `GET /reports/management`: Generate management report (summaries, exposures)

### API Example Definitions (FastAPI, OpenAPI 3 Schema)

#### Policy Endpoints
```yaml
GET /policies:
  summary: "Fetch list of policies"
  params:
    policy_number: string
    business_name: string
  responses:
    200:
      description: "List of matching policies"
      content:
        application/json:
          schema:
            type: array
            items: Policy
```

#### Claim Registration
```yaml
POST /claims:
  summary: "Register a new claim"
  requestBody:
    required: true
    content:
      application/json:
        schema: ClaimCreate
  responses:
    201:
      description: "Claim registered; claim number assigned"
      content:
        application/json:
          schema: Claim
    400:
      description: "Validation error or ineligible policy"
```

#### Adjuster Assignment
- Conducted as part of claim registration; assignment logic invoked server-side, outcome included in claim details.

#### Reporting Endpoints
- `GET /reports/operations` and `/reports/management`: return structured arrays (JSON) for claims summaries, adjuster assignments, exposures per business.

---

## 5. Data Model Specification

### Policy Table
- `policy_id` (PK, UUID or integer)
- `policy_number` (unique)
- `business_name`
- `business_type`
- `address`
- `contact_info`
- `coverage_types` (JSON/text array)
- `coverage_limit`
- `deductible`
- `effective_date`
- `expiry_date`
- `status` (active/inactive)

### Claim Table
- `claim_id` (PK, UUID or integer)
- `claim_number` (unique)
- `policy_id` (FK)
- `loss_date`
- `report_date`
- `loss_type`
- `cause`
- `estimated_loss_amount`
- `description`
- `adjuster_id` (FK, nullable)
- `status` (Registered, Assigned, Under Examination, Approved, Denied, Closed)

### Adjuster Table
- `adjuster_id` (PK, integer)
- `name`
- `area` (geographic, string)
- `qualification` (string/category)
- `assigned_claims_count`

### Reporting Data
- Reports generated from denormalized views (claims, policies, adjusters) — no separate storage

---

## 6. Non-Functional Requirements (NFRs) & Error Handling

| NFR                    | Value             | Rationale                                    |
|------------------------|-------------------|-----------------------------------------------|
| Response Time (UI/API) | <500ms p95        | Sub-second UX for policy search & claims      |
| Uptime                 | 99.9% (Mon-Fri)   | Meets business hours reliability expectation  |
| Data Privacy           | Masking for PII   | Compliance/privacy for business users         |
| Data Volume            | <50k policies     | SQLite is adequate for expected volume        |
| Error Handling         | API 400/409, UI alerts | Immediate feedback, explicit error codes     |
| Availability           | Single node, restart recovery | Tolerates transient node failures           |
| Reporting Performance  | <10s for batch    | Reports computed in-memory <10s (small scale) |

### Error Handling
- API returns explicit error codes (`400`, `409`, `422`) with message detail (e.g., missing fields, policy status)
- SPA surfaces error banner/modals to user; out-of-scope workflows rejected with clear rationale

---

## 7. Observability: Signals, SLOs, Alerts, Dashboards

| Signal            | Type     | Purpose/SLI        | SLO/Alert Condition              | Dashboard |
|-------------------|----------|--------------------|----------------------------------|-----------|
| API Latency       | metric   | Response time      | Alert if p95 > 500ms             | Yes       |
| API Errors        | metric   | Failure rate       | Alert if >2% errors/min          | Yes       |
| Claim Registration| log      | Audit trail        | Manual review via dashboard      | Yes       |
| Adjuster Assignment| trace   | Routing/path       | Alert if assignment fails        | Yes       |
| Reporting Jobs    | metric   | Performance        | Alert if >10s/report             | Yes       |
| Data Masking      | log      | Compliance audit   | Scheduled review                 | Yes       |

- All logs/metrics produced by backend (FastAPI); SPA logs client errors only (console, not centralized).
- No external observability tools; logs/metrics surfaced on admin dashboards, or local file/DB as available.

---

## 8. Scalability & Capacity

| Component       | Scaling Mechanism | Triggers/Thresholds                    | Max/Est. Capacity |
|-----------------|-------------------|----------------------------------------|-------------------|
| FastAPI Backend | Vertical scale    | Host CPU/Memory usage >80%             | 100 concurrent sessions, 50k records |
| SQLite DB       | File DB           | DB file >1GB, writes retry on lock     | 50k policies, 100k claims |
| SPA Frontend    | Browser scale     | N/A                                    | 100 concurrent users |
| Reporting Engine| In-memory batch   | Large batch (>5k rows), retry           | up to 10k rows/report |
| Adjuster Module | Rule eval         | N/A                                    | 10 adjusters, 2k claims/adjuster |

- No horizontal scaling; vertical, single-node only. DB file locks/retries for concurrent writes.
- Assumption A-01: low profile; volume triggers require hardware scale-up or migration (manual).

---

## 9. Module Dependencies

### Dependency Table

| Module           | Depends On        | Rationale                                |
|------------------|-------------------|-------------------------------------------|
| SPA Frontend     | FastAPI Backend   | REST API consumption                      |
| FastAPI Backend  | SQLite DB, Adjuster Logic, Reporting Engine | Data storage, business rules, output      |
| Adjuster Logic   | FastAPI Backend, SQLite DB | Invoked via API, reads/writes claims    |
| Reporting Engine | FastAPI Backend, SQLite DB | Read/aggregate data                     |
| Error Handling   | FastAPI Backend, SPA       | User feedback, error surfacing           |

### Module Dependency Diagram

```mermaid
flowchart TD
    spa["SPA Frontend"] -- "API Calls" --> api["FastAPI Backend"]
    api -- "DB Access" --> db["SQLite DB"]
    api -- "Assign Adjuster" --> logic["Adjuster Logic"]
    api -- "Reports" --> reporting["Reporting Engine"]
    logic -- "Read Claims" --> db
    reporting -- "Read Data" --> db
```

---

## 10. Architecture Decision Records (ADR)

### ADR-001: Stack Selection (Python 3.11+, FastAPI, SQLite)
- **Status:** Accepted (2026-12-17)
- **Context:** Need rapid E2E delivery, no scale, low complexity.
- **Decision:** Use Python 3.11+, FastAPI for async API, SQLite for embedded DB.
- **Options Considered:** Flask, Django, external DBMS.
- **Consequences:** Simple deployment, limited concurrency, migration required for scale.

### ADR-002: SPA Frontend, No SSR
- **Status:** Accepted (2026-12-17)
- **Context:** User flow is CRUD-heavy, minimal complex rendering.
- **Decision:** Deliver HTML/JavaScript SPA, serve static assets only.
- **Options Considered:** SSR (Django/FastAPI Jinja), multi-page apps.
- **Consequences:** Faster loads/UX, limited SEO, easier API integration.

### ADR-003: No Authentication or External Integrations
- **Status:** Accepted (2026-12-17)
- **Context:** Requirements prohibit login/third parties.
- **Decision:** Do not implement auth, external APIs, or integrations.
- **Options Considered:** Local-only, minimal field validation.
- **Consequences:** Low security, simple flows, no risk of OAuth/token handling.

### ADR-004: Adjuster Assignment Logic (Rule-Based)
- **Status:** Accepted (2026-12-17)
- **Context:** Assignment must follow geographic/qualification rules, no ML needed.
- **Decision:** Hard-code rules; reassignable via config.
- **Options Considered:** ML scoring, complex dynamic routing.
- **Consequences:** Transparent logic, easy modification, no learning/optimization.

### ADR-005: Reporting Engine (In-Memory, Synchronous)
- **Status:** Accepted (2026-12-17)
- **Context:** Reports required for claims, exposures.
- **Decision:** Batch reports generated in-memory, backend outputs JSON; bulk export up to 10k rows.
- **Options Considered:** Persistent report storage, async jobs.
- **Consequences:** Simple for small scale, slower for large data, migration required.

---

## 11. Appendix: References
- [1] Business Requirement Document (BRD)_v1
- User request (2026-12-17)
