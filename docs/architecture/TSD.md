# Technical Specification Document: Cyber Liability Insurance Web Application

**Date:** 2026-12-17  
**Version:** 1.0  
**Status:** Draft for implementation  
**Architecture mode:** DEEP (regulated insurance data and material pricing/claims decisions)

## 1. Document Approach

### 1.1 Project profile

- **Archetype:** Transactional single-page web application with workflow state transitions for submissions, quotes, policies, and claims.
- **Interaction style:** Browser-to-FastAPI synchronous JSON/HTTP calls; domain modules execute in-process; no asynchronous broker or external integration.
- **Data profile:** Relational SQLite persistence with ACID transactions, foreign-key traceability, monetary values stored as integer minor units, and append-only audit events.
- **Security/compliance driver:** Sensitive insurance and cyber-risk data, auditability, privacy and retention concerns; authentication is explicitly out of scope, so deployment is restricted to a controlled environment with compensating controls.
- **Scale assumption:** Controlled prototype or small internal deployment, capped at 10 concurrent users and 5 write requests/second; SQLite is not designed for internet-scale or multi-instance operation.

### 1.2 Mode and tailoring

DEEP mode is selected because the domain is insurance, pricing and claims decisions are material, and the BRD identifies privacy, audit, retention, and jurisdictional compliance concerns. The design remains a modular monolith because the requested technology and SQLite constrain operational complexity.

| Topic | Included / omitted | Signal and treatment |
|---|---|---|
| Scope and decisions | Included | BR-1.1–BR-6.4, explicit stack constraints, ADRs |
| Architecture and runtime flows | Included | Multi-step quote-to-policy and claim lifecycles |
| Domain rules and state models | Included | Risk referral, quote eligibility, policy binding, claim coverage review |
| Relational data design | Included | BRD Section 8 and SQLite constraint |
| REST API contracts | Included | FastAPI frontend/backend boundary |
| Event/messaging design | Omitted | No broker or asynchronous requirement |
| External integrations | Omitted | Explicitly prohibited |
| Authentication and role matrix | Omitted as an implementation capability | User explicitly requires no authentication; compensating deployment controls are specified |
| Deployment and resilience | Included | Local/single-host operation, backup and recovery assumptions |
| Observability, scalability, dependencies, ADRs | Included | Mandatory architecture anchors and operational risk |
| Migration/cutover | Omitted | No legacy source or migration requirement |
| Notifications, payments, documents | Omitted | No corresponding requirement or integration |

### 1.3 Technology stack

| Layer | Choice | Source and rationale |
|---|---|---|
| Runtime | Python 3.11+ | Explicit user constraint; type hints, Decimal, and maintained async-capable runtime |
| API | FastAPI, Uvicorn, Pydantic v2 | Explicit FastAPI constraint; OpenAPI generation and request validation |
| Persistence | SQLite 3 with SQLAlchemy 2.x and Alembic | Explicit SQLite constraint; relational constraints and migrations |
| Frontend | One static HTML page with vanilla JavaScript and CSS | Explicit single-page HTML/JavaScript constraint; no build tool or SPA framework |
| Testing | pytest, httpx TestClient, SQLite temporary databases | Fit for Python/FastAPI and deterministic local tests |
| Logging | Python structured JSON logging with correlation IDs | No external observability integration is allowed; supports local audit/diagnostics |
| Packaging | `pyproject.toml`, virtual environment, Uvicorn | Reproducible local execution |

## 2. Purpose, Scope, Assumptions, and Decisions

### 2.1 Purpose

Provide a self-contained application that captures cyber insurance submissions, records cyber-risk assessment, calculates a traceable quote, binds and maintains policy records, and manages claims from first notice of loss through closure. The system is an operationally constrained internal application, not a production public-insurance platform.

### 2.2 Scope

**In scope:** applicant and submission intake; cyber-risk profile; configurable-in-code validation and rating rules; risk assessment and manual-review outcomes; quote calculation; policy binding, changes, renewal and cancellation history; FNOL and claim lifecycle; audit events; local persistence; browser workflow UI; REST API; backup/restore procedure.

**Out of scope:** authentication, authorization, identity federation, external integrations, payment processing, notifications, document storage, predictive underwriting, threat-intelligence feeds, multi-tenant isolation, mobile clients, and deployment to a horizontally scaled multi-instance environment.

### 2.3 Assumptions

| ID | Assumption | Design consequence |
|---|---|---|
| A-01 | The application runs on a controlled workstation or private network; users are trusted at the network boundary because authentication is excluded. | Bind to localhost by default; require private-network deployment for shared use; display a security warning in deployment documentation. |
| A-02 | Initial operating targets are 10 concurrent users, 5 write requests/second peak, 20 read requests/second peak, and 100,000 total business records. | SQLite and one Uvicorn process are acceptable; capacity limits are explicit. |
| A-03 | Currency is USD and monetary amounts are stored as integer cents; product owners may change the currency before operational use. | Avoid binary floating-point; quote output includes currency and rounding policy. |
| A-04 | Underwriting, rating, policy, claim, and retention rules are supplied as versioned application configuration before operational use. | Rule version is persisted with each assessment and quote; unsupported cases are referred rather than guessed. |
| A-05 | No claim or policy binary files are stored in v1; only text notes and document references are retained. | No file-upload attack surface; OQ-13 remains a future change requiring storage design. |
| A-06 | A daily database backup to a separate protected local path is available. | Target RPO is 24 hours and target RTO is 4 hours; restore is operator-driven. |

### 2.4 Key decisions

| Decision | Choice | Rationale | ADR |
|---|---|---|---|
| Application topology | Modular monolith | Keeps deployment and transactions simple for SQLite and no integrations; modules remain separable. | ADR-001 |
| Persistence | SQLite with SQLAlchemy and Alembic | Explicit constraint, ACID relationships, easy local operation. | ADR-002 |
| Pricing arithmetic | Integer cents with `Decimal` at boundaries | Prevents monetary rounding errors and preserves reproducibility. | ADR-003 |
| Rule handling | Versioned deterministic rules in application configuration | No external rating engine; every decision must be reproducible and reviewable. | ADR-004 |
| Identity posture | No authentication; controlled-network deployment | Directly honors request while reducing exposure through network and host controls. | ADR-005 |
| Audit model | Append-only audit table in the same transaction as material changes | Prevents records without corresponding decision history. | ADR-006 |
| Frontend | Static HTML/vanilla JavaScript | Meets single-page constraint and minimizes dependency/build complexity. | ADR-007 |
| Backup and operations | Single host, daily backup, manual restore | Matches SQLite and stated scale; avoids false HA claims. | ADR-008 |

## 3. System Architecture

### 3.1 Logical architecture

```mermaid
flowchart LR
    browser["Single-page HTML and JavaScript"]
    api["FastAPI application"]
    intake["Submission and risk module"]
    quote["Quote and rating module"]
    policy["Policy administration module"]
    claims["Claims module"]
    audit["Audit module"]
    db[("SQLite database")]
    browser -->|"HTTPS or localhost HTTP JSON"| api
    api -->|"in-process calls"| intake
    api -->|"in-process calls"| quote
    api -->|"in-process calls"| policy
    api -->|"in-process calls"| claims
    intake -->|"SQLAlchemy transactions"| db
    quote -->|"SQLAlchemy transactions"| db
    policy -->|"SQLAlchemy transactions"| db
    claims -->|"SQLAlchemy transactions"| db
    audit -->|"append audit events"| db
    intake -.->|"audit command"| audit
    quote -.->|"audit command"| audit
    policy -.->|"audit command"| audit
    claims -.->|"audit command"| audit
```

### 3.2 Component responsibilities

| Component | Responsibility | Transaction boundary |
|---|---|---|
| Static frontend | Render navigation and forms; call JSON API; display validation and lifecycle status; never calculate authoritative premiums. | None |
| API layer | Route/version endpoints, parse Pydantic requests, add correlation ID, map domain errors to HTTP responses, enforce payload size and method limits. | Delegates to service transaction |
| Intake module | Applicant, submission, cyber profile, coverage selection, completeness validation. | One command transaction |
| Risk module | Apply rule version, produce risk result or manual review, persist inputs and decision. | One assessment transaction |
| Quote/rating module | Validate quote prerequisites, calculate premium, store factors and status. | One quote transaction |
| Policy module | Bind approved quotes, maintain policy versions and status transitions. | One policy command transaction |
| Claims module | FNOL, coverage review, investigation, settlement/litigation and closure events. | One claim command transaction |
| Audit module | Append immutable material-change events with before/after JSON and correlation ID. | Same transaction as command |
| Repository/infrastructure | SQLAlchemy session management, repositories, migrations, SQLite pragmas, backup utility. | Provides unit-of-work |

### 3.3 Layering and dependency rule

HTTP routes depend on Pydantic schemas and application services; services depend on domain rules and repositories; repositories depend on SQLAlchemy models and SQLite. Domain modules do not import FastAPI. Cross-module calls use service interfaces and cannot directly mutate another module's tables except through repository contracts.

## 4. End-to-End Runtime Flows

### 4.1 Submission through quote and policy

```mermaid
sequenceDiagram
    participant U as Browser User
    participant F as FastAPI
    participant D as Domain Modules
    participant S as SQLite
    U->>F: Submit intake or workflow command
    F->>F: Validate request and create correlation ID
    F->>D: Execute transaction
    D->>S: Read referenced records
    S-->>D: Return data
    D->>D: Apply business rule and calculate result
    D->>S: Persist result and audit event
    S-->>D: Commit transaction
    D-->>F: Return resource and status
    F-->>U: JSON response and validation errors if any
```

1. Create or update applicant and submission.
2. Validate required fields and coverage choices; incomplete records remain `INCOMPLETE`.
3. Run risk assessment using a persisted rule version. Missing or exceptional inputs produce `MANUAL_REVIEW`.
4. Calculate quote only for `ELIGIBLE` or approved manual-review results. Store every factor, formula version, and premium.
5. Underwriting user marks quote `APPROVED`, `DECLINED`, `REFERRED`, or `EXPIRED` through an explicit transition.
6. Policy module allows binding only from `APPROVED`; it creates a policy and initial policy version in one transaction.
7. Any material update writes an audit event with actor/process, correlation ID, and changed values.

### 4.2 Claim lifecycle

1. Create FNOL linked to a policy where known; otherwise store `POLICY_UNRESOLVED` and block final coverage outcome.
2. Verify policy dates and affected coverage; claim remains `COVERAGE_REVIEW` until a decision is recorded.
3. Add investigation events, notes, loss amount, cause, liability evaluation, and evidence references.
4. Transition to `SETTLEMENT`, `LITIGATION`, `DENIED`, or `CLOSED` only through transition validation.
5. Record outcome and event date; closure requires a final outcome and closure note.

### 4.3 Failure handling

| Failure | API response | Persistence behavior |
|---|---|---|
| Pydantic validation error | HTTP 422 with field errors | No transaction opened |
| Business precondition failure | HTTP 409 with stable error code | Transaction rolled back; no audit event |
| Unknown resource | HTTP 404 | No write |
| SQLite busy/lock | HTTP 503 with retry guidance | Transaction rolled back; structured error log |
| Unexpected exception | HTTP 500 with correlation ID only | Rollback; full stack trace excluded from response |

## 5. Domain Lifecycles and Business Rules

### 5.1 Submission and assessment states

| Entity | States | Allowed transitions |
|---|---|---|
| Submission | `DRAFT`, `INCOMPLETE`, `COMPLETE`, `UNDER_ASSESSMENT`, `QUOTED`, `CLOSED` | DRAFT→INCOMPLETE/COMPLETE; INCOMPLETE→COMPLETE; COMPLETE→UNDER_ASSESSMENT; UNDER_ASSESSMENT→QUOTED/CLOSED; QUOTED→CLOSED |
| Risk assessment | `PENDING`, `ELIGIBLE`, `INELIGIBLE`, `MANUAL_REVIEW`, `APPROVED`, `REJECTED` | PENDING→ELIGIBLE/INELIGIBLE/MANUAL_REVIEW; MANUAL_REVIEW→APPROVED/REJECTED |
| Quote | `DRAFT`, `REFERRED`, `APPROVED`, `DECLINED`, `EXPIRED` | DRAFT→REFERRED/APPROVED/DECLINED/EXPIRED; REFERRED→APPROVED/DECLINED/EXPIRED |
| Policy | `BOUND`, `ACTIVE`, `ENDORSED`, `RENEWED`, `CANCELLED`, `EXPIRED` | BOUND→ACTIVE/CANCELLED; ACTIVE→ENDORSED/RENEWED/CANCELLED/EXPIRED; ENDORSED→ACTIVE/CANCELLED; RENEWED→ACTIVE |
| Claim | `REPORTED`, `COVERAGE_REVIEW`, `INVESTIGATING`, `SETTLEMENT`, `LITIGATION`, `DENIED`, `CLOSED` | REPORTED→COVERAGE_REVIEW; COVERAGE_REVIEW→INVESTIGATING/DENIED; INVESTIGATING→SETTLEMENT/LITIGATION/DENIED; SETTLEMENT/LITIGATION→CLOSED |

### 5.2 Deterministic rating contract

The authoritative rating function accepts `(risk_result, coverage_selections, rule_version)` and returns `(premium_cents, factors[], currency, formula_version)`. It must:

- reject missing required inputs with a stable `RATING_INPUT_MISSING` error;
- reject unsupported coverage combinations with `COVERAGE_COMBINATION_UNSUPPORTED`;
- calculate using `Decimal`, round once using `ROUND_HALF_UP`, and convert to integer cents;
- persist each factor as `{code, description, multiplier_or_amount, source}`;
- never use client-supplied premium values;
- persist a formula/rate version so a quote can be reproduced after rules change.

Illustrative rule structure (configuration, not client input): base rate by coverage and limit band; risk multiplier; deductible credit; industry modifier; then minimum premium. The exact commercial values are intentionally not invented and must be supplied under A-04.

### 5.3 Preconditions

- Quote creation requires a complete submission and risk result `ELIGIBLE` or `APPROVED`.
- Policy binding requires quote `APPROVED`, valid effective/expiry dates, and a unique policy number.
- Claim final coverage decisions require a resolvable policy and a coverage review event.
- All state transitions are validated server-side against the transition table and recorded in audit history.

## 6. Data Design and SQLite Implementation

### 6.1 Entity model

```mermaid
erDiagram
    APPLICANT ||--o{ SUBMISSION : has
    SUBMISSION ||--o| RISK_ASSESSMENT : receives
    SUBMISSION ||--o{ COVERAGE_SELECTION : requests
    SUBMISSION ||--o{ QUOTE : produces
    QUOTE ||--o| POLICY : binds
    POLICY ||--o{ POLICY_VERSION : contains
    POLICY ||--o{ CLAIM : covers
    CLAIM ||--o{ CLAIM_EVENT : records
    APPLICANT {
        string id PK
        string legal_name
        string industry
    }
    SUBMISSION {
        string id PK
        string applicant_id FK
        string status
        datetime created_at
    }
    RISK_ASSESSMENT {
        string id PK
        string submission_id FK
        string result
        datetime assessed_at
    }
    COVERAGE_SELECTION {
        string id PK
        string submission_id FK
        string coverage_type
        decimal limit_amount
        decimal deductible_amount
    }
    QUOTE {
        string id PK
        string submission_id FK
        decimal premium_amount
        string status
    }
    POLICY ||--o{ AUDIT_EVENT : produces
    CLAIM ||--o{ AUDIT_EVENT : produces
    AUDIT_EVENT {
        string id PK
        string entity_type
        string entity_id
        string event_type
        datetime event_at
    }
```

### 6.2 Tables and constraints

| Table | Required columns and constraints | Indexes |
|---|---|---|
| `applicant` | `id TEXT PK`, `legal_name TEXT NOT NULL`, `industry TEXT NOT NULL`, profile JSON text, timestamps | `legal_name` for search |
| `submission` | `id TEXT PK`, `applicant_id FK`, status CHECK, `version INTEGER`, timestamps | `(status, created_at)`, `applicant_id` |
| `risk_assessment` | `id PK`, `submission_id UNIQUE FK`, result CHECK, `rule_version`, factors JSON, notes, assessed_at | `(result, assessed_at)` |
| `coverage_selection` | `id PK`, `submission_id FK`, coverage type, limit/deductible INTEGER cents, endorsement JSON, term dates | `(submission_id, coverage_type)` |
| `quote` | `id PK`, `submission_id FK`, risk reference FK, premium INTEGER cents, currency, factors JSON, formula version, status CHECK | `(status, created_at)`, `submission_id` |
| `policy` | `id PK`, `quote_id UNIQUE FK`, `policy_number UNIQUE`, dates, premium cents, status CHECK | `(status, effective_date)`, `policy_number` |
| `policy_version` | `id PK`, `policy_id FK`, sequential version, change type, snapshot JSON, effective_at | `(policy_id, version UNIQUE)` |
| `claim` | `id PK`, `policy_id nullable FK`, claim number UNIQUE, dates, claimed/settled cents, status CHECK, outcome | `(policy_id, status)`, `(reported_at)` |
| `claim_event` | `id PK`, `claim_id FK`, event type, notes, event JSON, event_at | `(claim_id, event_at)` |
| `audit_event` | `id PK`, entity type/id, action, actor label, correlation ID, before/after JSON, event_at; application never updates/deletes | `(entity_type, entity_id, event_at)`, `(event_at)` |
| `rule_version` | `id PK`, rule type, version, definition JSON, active flag, created_at | `(rule_type, active)` |

Enable `PRAGMA foreign_keys=ON`, `journal_mode=WAL`, `busy_timeout=5000`, and `synchronous=FULL` for the application connection. WAL improves reader concurrency but does not make multiple application hosts safe. Use Alembic migrations; never mutate production schema by ad hoc startup DDL.

Retention is configurable by policy, but until a jurisdiction-specific schedule is approved, the application must not auto-delete business or audit records. A scheduled export/backup and manual legal-hold procedure are required before any purge feature is enabled.

## 7. REST API and Frontend Contract

### 7.1 API conventions

- Prefix all endpoints with `/api/v1`.
- JSON request/response bodies use ISO-8601 UTC timestamps and integer cents for money.
- Every response includes `X-Correlation-ID`; clients may supply a valid UUID, otherwise the server generates one.
- Error shape: `{"error_code":"...","message":"safe message","field_errors":[],"correlation_id":"..."}`.
- No authentication header is required by design; deployment must restrict network access.
- Mutating requests use `Idempotency-Key` where the frontend can retry a command; server stores command key and response hash for 24 hours.

### 7.2 Endpoint catalogue

| Method | Path | Purpose | Success | Key errors |
|---|---|---|---|---|
| `GET` | `/healthz` | Liveness | 200 | 503 if database unavailable |
| `GET` | `/readyz` | Readiness including migration/database check | 200 | 503 |
| `GET` | `/api/v1/submissions` | Search/list submissions with bounded pagination | 200 | 400 |
| `POST` | `/api/v1/submissions` | Create applicant, submission, coverages | 201 | 422, 409 |
| `GET` | `/api/v1/submissions/{id}` | Retrieve intake and assessment | 200 | 404 |
| `PATCH` | `/api/v1/submissions/{id}` | Update intake while editable | 200 | 404, 409, 422 |
| `POST` | `/api/v1/submissions/{id}/assessments` | Run risk assessment/manual review | 201 | 409, 422 |
| `POST` | `/api/v1/submissions/{id}/quotes` | Calculate and store quote | 201 | 409, 422 |
| `PATCH` | `/api/v1/quotes/{id}/status` | Approve/decline/refer/expire | 200 | 404, 409, 422 |
| `POST` | `/api/v1/quotes/{id}/bind` | Create policy from approved quote | 201 | 404, 409, 422 |
| `GET` | `/api/v1/policies/{id}` | Retrieve policy and versions | 200 | 404 |
| `POST` | `/api/v1/policies/{id}/events` | Record endorsement, renewal, cancellation | 201 | 409, 422 |
| `POST` | `/api/v1/claims` | Create FNOL | 201 | 404, 422 |
| `GET` | `/api/v1/claims/{id}` | Retrieve claim and event history | 200 | 404 |
| `POST` | `/api/v1/claims/{id}/events` | Investigation/coverage/settlement/litigation event | 201 | 409, 422 |
| `GET` | `/api/v1/audit` | Filter audit records by entity/time | 200 | 400 |

Pagination uses `limit` 1–100 and an opaque `cursor`; list queries have a 5-second timeout. Search fields are allowlisted; arbitrary SQL filters are prohibited.

### 7.3 Frontend behavior

The single page has tabs for Intake, Quotes, Policies, Claims, and Audit. Each tab loads bounded data, submits forms with `fetch`, disables the submit button during a request, renders field-level errors, and refreshes the relevant record after success. The browser treats all returned text as text content, never injects untrusted HTML, and does not store insurance data in localStorage. A visible banner states that the application has no login and must be used only in the approved controlled environment.

## 8. Security, Privacy, and Compliance Controls

### 8.1 No-authentication threat boundary

The absence of authentication is a deliberate scope constraint, not a security control. The supported deployment is localhost or a private network behind an existing trusted network boundary. The service must not be exposed directly to the public internet. If shared access beyond a trusted boundary is required, authentication becomes a mandatory scope change before deployment.

Controls: bind Uvicorn to `127.0.0.1` by default; require explicit `--host` override for private-network use; firewall the listening port; restrict database file permissions to the service account; run under a non-administrator OS user; disable directory listing; return no stack traces or sensitive values; use HTTPS termination for non-localhost traffic; and display the no-login warning in the UI.

### 8.2 Data protection

| Control | Implementation |
|---|---|
| Input validation | Pydantic strict types, length limits, allowlisted enums, date/amount range checks, and server-side domain validation |
| SQL injection | SQLAlchemy parameterized queries; no string-concatenated SQL; allowlisted sort/filter fields |
| Browser injection | `textContent`, safe DOM APIs, restrictive Content-Security-Policy, no inline script execution in production mode |
| Transport | Plain HTTP only for localhost; HTTPS required for private-network deployment with a managed certificate or reverse proxy |
| At-rest protection | File-system permissions; encrypted disk/volume supplied by host environment; backups stored in a separate protected directory |
| PII minimization | Store only BRD-required fields; do not log free-text cyber details, claim notes, or full request bodies |
| Secrets | No application secrets in source or SQLite; deployment certificates/keys are host-managed files with mode 600 |
| Audit | Append-only audit events in same transaction; audit endpoint is read-only and bounded |
| CSRF | Same-origin static frontend and API; if deployed cross-origin, reject cross-origin mutations and configure explicit CORS allowlist rather than wildcard |
| Abuse controls | Request body limit 1 MiB, list limit 100, query timeout 5 seconds, per-process mutation gate to reduce SQLite lock contention |

The application does not claim compliance with a specific insurance, privacy, or regulatory regime. Before operational use, legal owners must configure jurisdiction, retention, access, forms, and rate controls. Because authentication is excluded, the application cannot provide user-level access segregation; `actor_label` is an operator-supplied process label and is not proof of identity.

### 8.3 Audit semantics

Audit events are emitted for create, update, state transition, rating, bind, policy event, claim event, and rule change. Each event includes `event_id`, UTC timestamp, entity type/id, action, actor label, correlation ID, route, and redacted before/after JSON. Redaction removes secrets, raw credentials if accidentally submitted, and configured sensitive fields. The service exposes audit filtering but no update/delete operation.

## 9. Deployment, Operations, and Disaster Recovery

### 9.1 Deployment topology

```mermaid
flowchart TD
    user["Browser user"] --> app["FastAPI process"]
    app --> file[("SQLite database file")]
    app --> logs["Structured application logs"]
    file --> backup["Scheduled local backup copy"]
    backup --> restore["Manual restore procedure"]
```

Recommended deployment is one Linux host or developer workstation with Python 3.11+, a virtual environment, systemd (or equivalent process supervisor), and a protected application directory. Uvicorn runs one worker because multiple workers increase SQLite write contention. A reverse proxy may provide TLS only when the private-network deployment requires HTTPS; it is not a functional external integration.

### 9.2 Configuration

| Setting | Default | Constraint |
|---|---|---|
| `APP_ENV` | `development` | `production` disables debug responses |
| `DATABASE_URL` | `sqlite:///./data/cyber_insurance.db` | Absolute protected path recommended |
| `HOST` | `127.0.0.1` | Private address required for shared use |
| `PORT` | `8000` | Non-privileged port |
| `LOG_LEVEL` | `INFO` | Never log request bodies |
| `BACKUP_DIR` | `./backups` | Must be separate from database directory |
| `RULE_VERSION` | Explicit configured version | Quote and assessment must persist actual version |
| `RETENTION_MODE` | `hold` | No automatic deletion until approved schedule exists |

### 9.3 Backup, restore, and recovery

Use SQLite online backup API or a transactionally safe `.backup` command, not an arbitrary file copy while writes are active. Run daily and retain 14 backup generations, with one weekly copy retained for 8 weeks. Verify backup readability weekly by restoring to a disposable database and running integrity checks. Target RPO is 24 hours and target RTO is 4 hours under A-06. Restore procedure: stop application, preserve damaged database, restore latest verified backup, run `PRAGMA integrity_check`, apply migrations, start application, and verify `/readyz` plus representative read-only queries. Any lost post-backup work must be recorded as an operational incident.

### 9.4 Delivery and release controls

1. Run formatting and static checks (`ruff`, `mypy` where configured).
2. Run unit tests for rules, state transitions, money rounding, and redaction.
3. Run API integration tests against a temporary SQLite database and migration upgrade from an empty schema.
4. Run browser smoke tests for each tab and the main quote-to-policy/claim flow.
5. Run a security scan for dependency vulnerabilities and an SQL injection/XSS regression suite.
6. Build a versioned package, apply migrations once, perform backup, then start the process.
7. Roll back by stopping the process, restoring the prior package and database backup, and validating readiness.

## 10. Non-Functional Requirements and Capacity Targets

The BRD leaves numeric NFR values open. This TSD establishes implementation targets for the assumed controlled deployment; product/operations owners must approve them before production use.

| NFR | Target | Design mechanism | Verification |
|---|---:|---|---|
| API latency | p95 ≤250 ms and p99 ≤500 ms for ordinary reads/writes at 5 write/20 read RPS; quote calculation p95 ≤750 ms | Indexed queries, bounded payloads, in-process rules, WAL, single transaction | Locust or k6-style local load test with 10 concurrent users |
| Throughput | 5 writes/s peak, 20 reads/s peak, 100,000 records | One process, SQLite WAL, busy timeout, mutation serialization | 15-minute sustained load; zero lost transactions |
| Availability | 99.0% monthly during scheduled operating hours | Supervisor restart and readiness check; single-host limitation documented | Uptime probe, excluding planned maintenance |
| Data durability | 99.99% committed transaction durability | `synchronous=FULL`, transactional writes, daily verified backups | Crash/restart and restore drills |
| Recovery point | RPO ≤24 hours | Daily backup with 14 generations | Backup timestamp audit |
| Recovery time | RTO ≤4 hours | Documented stop/restore/migrate/start procedure | Quarterly restore exercise |
| Payload safety | Request body ≤1 MiB; response page/list ≤100 items | Middleware and pagination | Negative API tests |
| Audit completeness | 100% of material mutations have same-transaction audit event | Unit-of-work audit hook and integration tests | Mutation-to-audit reconciliation query |
| Accessibility/usability | Keyboard-operable primary forms; visible labels and error text; WCAG 2.1 AA target for core controls | Semantic HTML, focus management, contrast checks | Automated axe scan plus keyboard smoke test |
| Cost | Software runtime has no license cost; host target ≤$25/month incremental for a small private VM or existing workstation | Single process and SQLite; no managed services | Monthly host-cost review |

## 11. Risks, Constraints, and Mitigations

| Risk / constraint | Impact | Mitigation and exit condition |
|---|---|---|
| No authentication | High confidentiality risk | Controlled network only; add identity before any internet or untrusted shared deployment |
| SQLite write concurrency | Lock contention and downtime under growth | Serialize writes; monitor busy errors; migrate to PostgreSQL when sustained writes exceed 5/s or records exceed 100k |
| Missing rating and underwriting rules | Incorrect business decisions | Require versioned rule configuration and business sign-off; default unresolved cases to referral/manual review |
| Unspecified legal jurisdiction | Compliance gap | Configure retention/privacy/form/rate requirements before operational use; no automatic purge |
| Manual data entry/no integrations | Duplicate or stale data | Strong validation, references, audit history, and duplicate-warning search |
| No file storage | Evidence limitations for claims | Store references/notes only; scope a protected document store as a future architecture change if required |
| Single host | No automatic failover | Verified backups and restore drills; do not claim high availability |

## 12. Requirements Traceability

| BRD requirement | Addressed in | Design element |
|---|---|---|
| BR-1.1–BR-1.4 | §§3, 5, 6, 7 | Intake module, submission schema, validation, status, coverage table |
| BR-2.1–BR-2.3 | §§3, 4, 5, 7 | Versioned risk rules, eligibility/manual review, assessment endpoint |
| BR-3.1–BR-3.4 | §§5, 7, 10 | Deterministic cents-based rating, quote statuses, formula version |
| BR-4.1–BR-4.4 | §§4, 5, 6, 7 | Approved-quote binding, policy versions, lifecycle events, audit |
| BR-5.1–BR-5.5 | §§4, 5, 6, 7 | FNOL, claim events, coverage precondition, history |
| BR-6.1–BR-6.4 | §§6, 8, 9 | Immutable audit, retention hold, versioned rules, retrieval API |
| NFR-PERF-01 | §10 | p95/p99 targets, indexes, bounded queries |
| NFR-SEC-01 | §8 | Controlled boundary, input/output protections, no public exposure |
| NFR-AVAIL-01 | §§9, 10 | 99.0% single-host target and restart/backup controls |
| NFR-COMP-01 | §8, §11 | Configurable jurisdictional controls and explicit no-claim posture |
| NFR-UX-01 | §7.3, §10 | SPA labels, errors, keyboard operation, WCAG target |
| NFR-AUD-01 | §8.3, §10 | Same-transaction audit and query indexes |
| NFR-DATA-01 | §6 | SQLite relational schema, foreign keys, migrations, traceability |

## 13. Observability

The application uses structured JSON logs and local metrics files/stdout because external integrations are prohibited. Every request carries a correlation ID; logs contain timestamp, level, route, method, status, duration_ms, database operation class, and error_code, but not request bodies, cyber details, claim notes, or full response bodies.

| Signal | What is measured | Tool | SLI / SLO or threshold | Alert and action |
|---|---|---|---|---|
| Metrics | Request rate, p50/p95/p99 latency, 4xx/5xx rate | Python middleware, structured stdout | p95 ≤250 ms; 5xx <1% over 15 min | Investigate route logs; rollback if release-correlated |
| Metrics | SQLite busy/locked count and transaction duration | SQLAlchemy event hooks | Busy errors <0.1% of writes; p99 transaction <400 ms | Reduce concurrency, inspect long reads, restore from backup if corruption suspected |
| Metrics | Quote calculation failures and manual-review ratio | Domain counters | Calculation failures <1%; manual-review ratio is informational | Review rule version and missing input distribution |
| Metrics | Audit write failures | Audit hook counter | 0 failures; mutation must roll back if audit insert fails | Page operator; block writes until database is healthy |
| Logs | Validation, transition, database, and unexpected errors | JSON logging | 100% errors have correlation ID and stable code | Use correlation ID to reproduce; do not expose stack trace to browser |
| Logs | Backup completion and integrity result | Backup script logs | 1 successful verified backup per 24 h | Alert after 26 h; run manual backup and inspect disk |
| Traces | Request → service → repository timing | Correlation ID plus nested span fields; OpenTelemetry-compatible naming without exporter | 95% of sampled requests include route/service/db timings | Enable local trace capture during incident; no sensitive attributes |
| Audit | Material entity mutation history | SQLite `audit_event` | 100% mutation/audit reconciliation | Investigate transaction hook defect; restore only with audit preservation |

Dashboards are local HTML/CSV or operator log views for request health, database locks, backup age, quote errors, and audit failures. Log retention is 30 days by default; audit retention follows the approved business schedule and is not automatically purged under `RETENTION_MODE=hold`.

## 14. Scalability and Capacity

| Component | Scaling dimension | Strategy | Trigger and limits | Bottleneck and mitigation |
|---|---|---|---|---|
| Static frontend | Browser users | Stateless static assets, cache immutable CSS/JS | Up to 50 concurrent browser sessions per host target | Browser/network bandwidth; keep payload under 1 MiB |
| FastAPI process | Requests and CPU | One Uvicorn worker; async-compatible handlers but synchronous SQLite transaction executed safely | CPU >70% for 10 min or p95 >250 ms; max 1 worker on SQLite | Python CPU or lock contention; optimize queries first, then migrate DB before adding workers |
| Domain modules | Rule complexity | In-process pure functions; no per-request state | 5 writes/s and 20 reads/s assumed ceiling | Long rating/rule execution; enforce 750 ms quote timeout and profile rules |
| SQLite | Writes and data size | WAL, indexes, bounded queries, serialized mutations | Busy errors >0.1%, sustained writes >5/s, or DB >2 GB/100k records | Single-writer limit; migrate to PostgreSQL and revise ADR-002 |
| Backup job | Data volume | Online backup, compressed generations | Backup >30 min or database growth >20%/month | Disk and copy time; rotate 14 daily/8 weekly generations and alert |

Capacity estimate: at 5 writes/s sustained for an 8-hour day, the application could receive 144,000 writes/day, but the assumed business deployment is capped at 100,000 total records and normal usage is substantially lower. The stated peak is a safety test target rather than a promise of indefinite growth. Load tests must use 10 concurrent users, 5 write/s, 20 read/s, 15 minutes sustained, and a database containing at least 100,000 representative records. A migration decision is mandatory if any ceiling is exceeded.

## 15. Module Dependencies

| Module | Responsibility | Depends on internal modules | External dependencies | Type | Failure impact and fallback |
|---|---|---|---|---|---|
| API routes | HTTP contract and error mapping | All domain services, schemas | FastAPI, Pydantic | Sync/library | Endpoint unavailable; return stable error |
| Intake | Applicant/submission/coverage | Audit | SQLAlchemy, SQLite | Data/sync | Intake mutation rolls back if DB unavailable |
| Risk | Assessment and manual review | Intake read contract, Audit | Rule configuration | In-process/data | Assessment unavailable; leave submission under assessment |
| Rating | Premium calculation | Risk read contract, Audit | Decimal, rule configuration | In-process/data | Quote not created; return referral/input error |
| Policy | Binding and policy lifecycle | Rating, Audit | SQLAlchemy, SQLite | In-process/data | No bind/change; preserve current policy |
| Claims | FNOL and claim events | Policy read contract, Audit | SQLAlchemy, SQLite | In-process/data | Claim event rejected or remains unresolved |
| Audit | Append-only event history | Repository | SQLAlchemy, SQLite | Data | Entire material transaction rolls back |
| Repository | Unit-of-work and persistence | None | SQLAlchemy, SQLite | Library/data | All writes/readiness fail safely |
| Frontend | User interaction | API routes | Browser runtime | HTTP | UI shows correlation ID and retry guidance |

```mermaid
flowchart LR
    subgraph api["API layer"]
        routes["FastAPI routes"]
        schemas["Pydantic schemas"]
    end
    subgraph domain["Domain layer"]
        intake["Intake module"]
        risk["Risk module"]
        rating["Quote and rating module"]
        policy["Policy module"]
        claims["Claims module"]
        audit["Audit module"]
    end
    subgraph infra["Infrastructure layer"]
        repo["Repositories"]
        db[("SQLite")]
    end
    routes -->|"in-process"| schemas
    schemas -->|"validated command"| intake
    schemas -->|"validated command"| risk
    schemas -->|"validated command"| rating
    schemas -->|"validated command"| policy
    schemas -->|"validated command"| claims
    intake -->|"domain dependency"| risk
    risk -->|"domain dependency"| rating
    rating -->|"domain dependency"| policy
    policy -->|"coverage reference"| claims
    intake -.->|"audit dependency"| audit
    risk -.->|"audit dependency"| audit
    rating -.->|"audit dependency"| audit
    policy -.->|"audit dependency"| audit
    claims -.->|"audit dependency"| audit
    intake -->|"data access"| repo
    risk -->|"data access"| repo
    rating -->|"data access"| repo
    policy -->|"data access"| repo
    claims -->|"data access"| repo
    audit -->|"data access"| repo
    repo -->|"SQL"| db
```

No cyclic runtime dependency exists: claims reads policy through an interface; policy does not call claims. Audit is a dependency sink and does not call domain modules.

## 16. Architecture Decision Records

### ADR-001: Use a modular monolith
- **Status:** Accepted
- **Date:** 2026-12-17
- **Context:** The application has several business capabilities but no external integrations, broker, authentication, or required independent scaling; SQLite favors one process (BR-1.1–BR-6.4, A-01/A-02).
- **Decision:** Implement FastAPI routes over in-process domain modules with repository interfaces and explicit boundaries.
- **Options considered:** Microservices — independent deployment but excessive operational complexity and cross-service transactions; modular monolith — simple deployment and ACID workflows with later extraction seams.
- **Consequences:** Low operational overhead and consistent transactions; modules must maintain strict dependency rules and cannot scale independently.
- **Related:** §§3, 15; ADR-002.

### ADR-002: Use SQLite with SQLAlchemy and Alembic
- **Status:** Accepted
- **Date:** 2026-12-17
- **Context:** SQLite is an explicit user constraint and expected usage is controlled (A-02).
- **Decision:** Use SQLite 3, SQLAlchemy 2.x, Alembic, foreign keys, WAL, busy timeout, and full synchronous durability.
- **Options considered:** PostgreSQL — stronger concurrency and operations but violates the explicit database constraint; SQLite — meets constraint and local simplicity but has a single-writer ceiling.
- **Consequences:** Easy setup and ACID relationships; limited HA/concurrency, with migration trigger defined in §14.
- **Related:** §§6, 9, 14.

### ADR-003: Store money as integer cents
- **Status:** Accepted
- **Date:** 2026-12-17
- **Context:** Quotes, premiums, limits, deductibles, and settlements require deterministic monetary arithmetic (BR-3.2, BR-5.4, A-03).
- **Decision:** Accept decimal strings at API boundaries, calculate with `Decimal`, round once, and persist integer cents plus currency.
- **Options considered:** Floating point — simple but nondeterministic rounding; Decimal columns — expressive but SQLite affinity and serialization can vary; integer cents — exact and portable.
- **Consequences:** Reliable comparisons and audit reproduction; fractional-cent products require an explicit future precision decision.
- **Related:** §§5, 6, 7.

### ADR-004: Persist rule and formula versions
- **Status:** Accepted
- **Date:** 2026-12-17
- **Context:** Underwriting and rating inputs are unspecified and quote outcomes must be reviewable (BR-2.1–BR-3.3, A-04).
- **Decision:** Version configured risk/rating definitions and persist the exact version and factors on each assessment/quote.
- **Options considered:** Hard-coded unversioned rules — simple but not reproducible; external rating engine — richer but prohibited; versioned local rules — reproducible within a self-contained app.
- **Consequences:** Strong auditability; business rule releases require migration/configuration review.
- **Related:** §§5, 6, 8.

### ADR-005: Honor no authentication with a controlled deployment boundary
- **Status:** Accepted
- **Date:** 2026-12-17
- **Context:** User explicitly excludes authentication while BRD identifies sensitive cyber and insurance data (NFR-SEC-01, A-01).
- **Decision:** Require localhost/private-network deployment, host controls, TLS for shared private access, and a visible no-login warning; do not expose publicly.
- **Options considered:** Add authentication — safer but violates explicit scope; no controls — meets scope but unacceptable exposure; compensating network/host controls — honors scope with residual risk.
- **Consequences:** No user-level accountability or access segregation; any broader deployment requires a security scope revision.
- **Related:** §8; ADR-008.

### ADR-006: Make audit writes transactional and append-only
- **Status:** Accepted
- **Date:** 2026-12-17
- **Context:** BRD requires material decision history and retrievability (BR-6.1–BR-6.2, NFR-AUD-01).
- **Decision:** Insert a redacted audit event in the same database transaction as every material mutation and prohibit update/delete through the application.
- **Options considered:** Separate audit log file — can diverge from business transaction; post-commit audit — can be lost; same-transaction table — atomic and queryable.
- **Consequences:** Audit completeness is strong; audit table growth and redaction policy require operations management.
- **Related:** §§6, 8, 13.

### ADR-007: Use a single vanilla HTML/JavaScript page
- **Status:** Accepted
- **Date:** 2026-12-17
- **Context:** The frontend is explicitly required to be a single-page HTML/JavaScript application with no stated need for a framework.
- **Decision:** Serve one static page and use browser `fetch` against `/api/v1`; use semantic HTML and safe DOM APIs.
- **Options considered:** React/Vue — richer component model but violates the minimal explicit frontend constraint; server-rendered pages — not a single-page interaction model; vanilla JS — smallest dependency footprint.
- **Consequences:** Simple delivery and fewer dependencies; larger future UI complexity should prompt a separate frontend architecture decision.
- **Related:** §§3, 7, 10.

### ADR-008: Use daily verified backups with manual recovery
- **Status:** Accepted
- **Date:** 2026-12-17
- **Context:** SQLite/single-host deployment has no automatic failover and availability/recovery requirements were unspecified (NFR-AVAIL-01, A-06).
- **Decision:** Daily online backup, 14 daily generations, 8 weekly generations, weekly restore verification, RPO 24 hours, RTO 4 hours.
- **Options considered:** No backup — unacceptable data-loss risk; managed HA database — violates SQLite constraint and adds external infrastructure; local verified backup — compatible with scope and controlled deployment.
- **Consequences:** Recovery is operator-driven and up to 24 hours of data may be lost; growth or stricter RPO requires a new deployment/data-store decision.
- **Related:** §9; ADR-002.

## 17. Implementation Acceptance Gates

These are architecture implementation gates, not a standalone test plan:

1. `GET /readyz` remains unavailable until migrations and SQLite integrity checks pass.
2. Every BRD capability has at least one API path, domain service, persistence model, frontend interaction, and audit event.
3. Quote tests prove identical inputs plus identical rule version produce identical integer-cent premium and factors.
4. State transition tests reject every invalid transition and return HTTP 409 with a stable code.
5. Binding an unapproved quote, finalizing an unresolved claim, and deleting an audit event are impossible through the API.
6. SQL injection, reflected/stored XSS, oversized payload, and arbitrary filter tests fail closed.
7. Backup restore reconstructs a readable database and preserves business-to-audit traceability.
8. Load test meets §10 targets at the assumed 10 users/5 write RPS/20 read RPS profile.

## 18. Glossary

| Term | Meaning |
|---|---|
| FNOL | First Notice of Loss, the initial claim report |
| Risk result | Outcome of configured cyber underwriting assessment |
| Referral | Decision requiring manual underwriting or claims review |
| Quote | Priced offer linked to risk and coverage selections |
| Bind | Convert an approved quote into an issued policy |
| Policy version | Immutable snapshot of policy terms at a lifecycle event |
| Claim event | Investigation, coverage, settlement, litigation, or status history record |
| Correlation ID | Identifier connecting an HTTP request, logs, and audit event |
