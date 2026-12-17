# Technical Specification Document — Cyber Liability Insurance Web Application

**Date:** 2026-12-17  
**Version:** 1.0  
**Status:** Draft for implementation  
**Architecture mode:** STANDARD (a transactional SPA/API, seven business capabilities, one relational store, and no external integrations)

## 1. Document Approach

### 1.1 Project profile

- **Archetype:** transactional insurance workflow web application with operational reporting.
- **Interaction style:** browser SPA calling synchronous JSON REST endpoints; no asynchronous broker, scheduled integration, or external system.
- **Functional scope:** applicant and cyber-risk intake, eligibility and quotes, policy issuance/maintenance, FNOL and claims, reporting, and record integrity.
- **Data profile:** relational transactional records with sensitive insurance and claim data; SQLite is the mandated persistence technology.
- **Security/compliance:** authentication is explicitly absent; therefore the system is suitable only for a controlled environment until compensating controls and jurisdictional requirements are approved.

### 1.2 Mode and tailoring

The design uses STANDARD depth because the system has more than three meaningful modules and several related workflows, but no external integrations, distributed deployment, or regulated requirements have been specified.

| Topic | Decision | Signal and treatment |
|---|---|---|
| Architecture and components | Included | FastAPI, SPA, domain modules, repositories, SQLite. |
| Runtime flows and state lifecycles | Included | Quote-to-policy and FNOL-to-claim are multi-step workflows. |
| Data design | Included | Applicant, assessment, quote, policy, claim and history records are central. |
| REST contracts | Included | Browser/API boundary is synchronous HTTP JSON. |
| Security and data protection | Included, risk-focused | Sensitive data exists, but no authentication is allowed by the request. |
| Deployment and resilience | Included | Single-process deployment and SQLite backup behavior must be explicit. |
| Event/messaging design | Omitted | No asynchronous requirement or broker is in scope. |
| External integrations | Omitted | User explicitly requires none. |
| Multi-tenancy, payments, localization, migration | Omitted | No requirement or source system was provided. |

### 1.3 Technology stack

| Layer | Choice | Rationale |
|---|---|---|
| Frontend | Single-page HTML, CSS, and browser JavaScript | Directly mandated; no frontend framework or build dependency is required. |
| API/runtime | Python 3.11+ and FastAPI with Pydantic models | Mandated stack; provides typed validation and OpenAPI documentation. |
| Persistence | SQLite 3 with foreign keys and WAL mode | Mandated, ACID transactional storage suitable for the assumed controlled initial scale. |
| Database access | Python `sqlite3` with repository layer and parameterized SQL | Minimizes dependencies and makes schema/index behavior explicit. |
| Testing/tooling | `pytest`, FastAPI `TestClient`, Ruff, mypy | Lightweight quality gates compatible with the stack. |
| Packaging | `pyproject.toml`, virtual environment, Uvicorn | Reproducible local and single-host execution. |

### 1.4 Assumptions

- **A-01:** Initial operation is a single controlled deployment with up to 25 concurrent browser users, one application writer process, and one SQLite file.
- **A-02:** Currency is a single business currency; monetary values are stored as integer minor units (for example, cents), never floating point.
- **A-03:** The initial rating engine records underwriting-provided premium and eligibility inputs; no actuarial formula was supplied.
- **A-04:** Dates are ISO-8601 calendar dates and timestamps are UTC ISO-8601 values.
- **A-05:** The unauthenticated application is not internet-facing. Network restriction, host access control, and operational acceptance are mandatory compensating controls.
- **A-06:** SQLite backups are copied to protected local storage at least every 15 minutes while the application is running; restore is validated daily in a non-production directory.

## 2. Purpose, Scope, and Key Decisions

### 2.1 Purpose

Provide a self-contained browser application for recording and managing the cyber liability insurance lifecycle from applicant intake through quote, policy issuance, FNOL, claim examination, and operational reporting.

### 2.2 In scope

Applicant and organization records; cyber-risk assessments; eligibility decisions; quotes; quote acceptance/rejection; quote-to-policy conversion; policy search and maintenance; claim registration and unique claim numbering; assignment, examination, coverage matching, financial/status updates; operational reports; validation, referential integrity, and change history.

### 2.3 Out of scope

Authentication and authorization, external integrations, payments, notifications, external underwriting/fraud data, multi-region deployment, multi-language/currency support, mobile apps, and jurisdiction-specific compliance certification.

### 2.4 Key decisions

| Decision | Choice | Rationale | ADR |
|---|---|---|---|
| Application shape | Modular monolith | Shared transactions and small mandated deployment are more reliable than premature microservices. | ADR-001 |
| API contract | Versioned REST JSON under `/api/v1` | Fits a browser SPA and provides clear resource boundaries. | ADR-002 |
| Persistence | SQLite with normalized schema, FK enforcement, WAL | Meets the constrained initial scale while preserving transactional integrity. | ADR-003 |
| Authentication posture | No auth implementation; controlled-network compensating controls | Explicit user constraint; must not be misrepresented as secure public access. | ADR-004 |
| Money representation | Integer minor units | Avoids floating-point rounding errors. | ADR-005 |
| Deployment | One Uvicorn process behind a local/reverse-proxy boundary | Avoids SQLite multi-writer contention and keeps operations simple. | ADR-006 |

## 3. System Architecture

### 3.1 Logical architecture

```mermaid
flowchart LR
    browser["Single-page HTML and JavaScript"]
    subgraph app["FastAPI Application"]
        api["REST API routes"]
        domain["Domain services and business rules"]
        repo["Repository and transaction layer"]
        reports["Reporting queries"]
    end
    db[("SQLite database")]
    files["Static asset delivery"]
    browser -->|"HTTPS or local HTTP JSON"| api
    api -->|"in-process calls"| domain
    api -->|"report requests"| reports
    domain -->|"repository calls"| repo
    reports -->|"read-only SQL"| repo
    repo -->|"SQLite transactions"| db
    api -->|"static files"| files
```

### 3.2 Components

| Component | Responsibility | Boundary |
|---|---|---|
| Static SPA | Navigation, forms, validation hints, fetch calls, tables, error display. | Never contains authoritative business rules or database access. |
| API routes | Parse HTTP requests, validate Pydantic DTOs, map exceptions to status codes, emit correlation IDs. | Thin adapters; no SQL or workflow branching beyond dispatch. |
| Intake module | Applicant and cyber-risk assessment CRUD and completeness checks. | Owns applicant/assessment invariants. |
| Quote module | Eligibility decisions, quote lifecycle, acceptance/rejection, monetary validation. | Reads intake records; creates quotes and history atomically. |
| Policy module | Converts eligible accepted quotes and maintains policy terms/status. | Reads quote; enforces one policy per quote. |
| Claims module | FNOL, claim number generation, coverage/date checks, assignment, examination, status and financial data. | Reads policy; rejects invalid coverage associations. |
| Reporting module | Parameterized aggregate/read-only queries for status, workload, associations, and losses. | No mutation and no unbounded arbitrary SQL. |
| Repository/transaction layer | Connection lifecycle, migrations, parameterized SQL, transactions, optimistic version checks. | Only layer that accesses SQLite. |

### 3.3 Cross-cutting rules

- Every request receives an `X-Correlation-ID` (client-supplied valid UUID or server-generated UUID); it is returned in the response and written to logs.
- Pydantic validates shape and types; domain services validate cross-record rules and state transitions.
- All writes use one explicit SQLite transaction; failed validation performs no partial write.
- API responses use ISO-8601 dates/timestamps and integer minor-unit money fields.
- Database identifiers are opaque UUIDs; claim numbers are human-readable unique values such as `CLM-20261217-000001`.

### 3.4 Runtime flow: quote creation

```mermaid
sequenceDiagram
    participant U as Browser User
    participant F as FastAPI API
    participant D as Domain Service
    participant R as SQLite Repository
    U->>F: POST /api/v1/quotes
    F->>D: Validate applicant, risk, coverage and pricing
    D->>R: Read applicant and assessment
    R-->>D: Related records
    D->>R: Insert quote and status history
    R-->>D: Committed quote
    D-->>F: Quote response
    F-->>U: 201 Created
    alt Validation or business rule failure
        F-->>U: 400 or 409 problem response
    end
```

### 3.5 Runtime flow: claim registration

1. API validates policy ID, loss/report dates, loss type, cause, description, and non-negative estimated loss.
2. Claims service loads the policy inside the write transaction.
3. It verifies policy status is active and loss date is within the policy period.
4. It generates a claim ID and claim number, inserts the claim and initial history row, and commits.
5. A coverage mismatch is recorded as `UNDER_REVIEW`; an invalid policy/date returns `409 Conflict` and creates no claim.

### 3.6 Lifecycle states

| Aggregate | States | Allowed transitions |
|---|---|---|
| Quote | `DRAFT`, `READY`, `ACCEPTED`, `REJECTED`, `EXPIRED`, `CONVERTED` | Draft→Ready; Ready→Accepted/Rejected/Expired; Accepted→Converted. Updates to terms are blocked after Accepted. |
| Policy | `ACTIVE`, `SUSPENDED`, `EXPIRED`, `CANCELLED`, `CLOSED` | Active→Suspended/Expired/Cancelled/Closed; Suspended→Active/Cancelled; terminal states cannot be reactivated without a new policy decision. |
| Claim | `FNOL`, `ASSIGNED`, `UNDER_REVIEW`, `ADJUDICATION_READY`, `APPROVED`, `DECLINED`, `CLOSED` | FNOL→Assigned/Under Review; Assigned→Under Review; Under Review→Adjudication Ready/Declined; Adjudication Ready→Approved/Declined; Approved/Declined→Closed. |

## 4. Domain Rules and Validation

| Rule | Implementation |
|---|---|
| Required intake | Applicant organization name and contact email are required; risk assessment must contain a non-empty JSON response object and `COMPLETED` status before quote `READY`. |
| Quote readiness | Coverage type, positive limits, non-negative deductible, positive premium, and valid period are required. `period_end >= period_start`. |
| Quote conversion | Only `ACCEPTED` quotes convert; a unique database constraint prevents a second policy for the same quote. |
| Policy coverage | Claim loss date must satisfy `period_start <= loss_date <= period_end`, and status must be `ACTIVE`. |
| Claim amount | Estimated loss is integer minor units `>= 0`; all financial updates reject negative values. |
| State transitions | A transition matrix is checked before update; invalid transitions return `409 Conflict`. |
| Concurrency | Mutable records include `row_version`; update requests include the version read by the browser. Mismatch returns `409 Conflict` with reload guidance. |
| Referential integrity | SQLite foreign keys are enabled on every connection; dependent records cannot reference missing parents. |
| Deletion | Business aggregates are soft-retired through status/history; physical deletion is disabled for policy and claim records. |

## 5. Data Design

### 5.1 Relational model

```mermaid
erDiagram
    APPLICANT ||--o{ CYBER_RISK_ASSESSMENT : has
    APPLICANT ||--o{ QUOTE : requests
    CYBER_RISK_ASSESSMENT ||--o{ QUOTE : informs
    QUOTE ||--o| POLICY : converts_to
    APPLICANT ||--o{ POLICY : owns
    POLICY ||--o{ CLAIM : covers
    CLAIM ||--o{ CLAIM_ASSIGNMENT : receives
    CLAIM ||--o| CLAIM_EXAMINATION : has
    APPLICANT {
        string applicant_id PK
        string organization_name
        string contact_email
        datetime created_at
    }
    QUOTE {
        string quote_id PK
        string applicant_id FK
        string status
        decimal premium
        date valid_from
        date valid_to
    }
    POLICY {
        string policy_id PK
        string quote_id FK
        string status
        decimal premium
        date period_start
        date period_end
    }
    CLAIM {
        string claim_id PK
        string policy_id FK
        string claim_number UK
        string status
        decimal estimated_loss
    }
```

### 5.2 Tables and constraints

| Table | Key columns and constraints | Indexes |
|---|---|---|
| `applicant` | `applicant_id TEXT PK`; organization name, contact fields, timestamps, `row_version INTEGER NOT NULL`. | `organization_name`; normalized contact email. |
| `cyber_risk_assessment` | `assessment_id TEXT PK`; applicant FK; `responses_json TEXT`; status; assessment date; row version. | `(applicant_id, status)`. |
| `eligibility_decision` | decision ID; applicant and assessment FKs; outcome, rationale, decision date. | `(applicant_id, decision_date DESC)`. |
| `quote` | quote ID PK; applicant/assessment FKs; terms; `premium_minor INTEGER`; status; period; row version. | `(applicant_id, status)`; `(status, created_at)`. |
| `policy` | policy ID PK; quote FK `UNIQUE`; applicant FK; terms; status; period; row version. | `(applicant_id, status)`; `(status, period_start, period_end)`. |
| `claim` | claim ID PK; policy FK; claim number `UNIQUE`; loss/report facts; `estimated_loss_minor`; status/financial status; row version. | `(policy_id, status)`; `(status, created_at)`; `loss_date`. |
| `claim_assignment` | assignment ID PK; claim FK; adjuster reference; assignment date; active flag. | `(claim_id, active)`; `(adjuster_ref, assignment_date)`. |
| `claim_examination` | examination ID PK; claim FK `UNIQUE`; findings, coverage match, loss summary, decision. | `coverage_match`. |
| `status_history` | history ID PK; aggregate type/id; prior/new status; rationale; changed timestamp; correlation ID. | `(aggregate_type, aggregate_id, changed_at)`. |
| `audit_event` | event ID PK; aggregate, operation, changed fields JSON, correlation ID, timestamp. | `(aggregate_type, aggregate_id, created_at)`. |

SQLite DDL shall enable `PRAGMA foreign_keys = ON`, `PRAGMA journal_mode = WAL`, `PRAGMA busy_timeout = 5000`, and `PRAGMA synchronous = NORMAL` for each connection. Schema migrations are numbered SQL files under `migrations/`; startup applies only forward migrations within a transaction and fails fast if a migration cannot be applied.

### 5.3 Data handling

- Store monetary amounts as `INTEGER` minor units with a documented currency code at application configuration level.
- Store risk responses, findings, and loss summaries as validated JSON text; limit each JSON document to 256 KiB and reject larger payloads.
- Do not log request bodies, contact details, risk responses, descriptions, or financial amounts. Logs contain IDs, operation, status, duration, and correlation ID.
- Use soft-retirement/status changes for policy and claim records. A 7-year retention assumption applies to operational and audit records until the business supplies a jurisdiction-specific period.
- Backup the SQLite file using a consistent backup API or application pause/checkpoint, not a blind copy during an active write.

## 6. REST API Contract

Base path: `/api/v1`. Content type: `application/json`. OpenAPI is generated by FastAPI at `/openapi.json`; interactive documentation is disabled in the controlled deployment unless explicitly enabled for development.

| Method and path | Purpose | Success | Main errors |
|---|---|---|---|
| `POST /applicants` | Create applicant | `201` applicant | `400`, `409` |
| `GET /applicants/{id}` | Read applicant and latest assessment summary | `200` | `404` |
| `PUT /applicants/{id}` | Update applicant with `row_version` | `200` | `400`, `404`, `409` |
| `POST /applicants/{id}/risk-assessments` | Create/update risk assessment | `201`/`200` | `400`, `404`, `409` |
| `POST /quotes` | Create eligibility-backed quote | `201` quote | `400`, `404`, `409` |
| `GET /quotes/{id}` | Read quote | `200` | `404` |
| `PATCH /quotes/{id}/status` | Apply quote transition | `200` | `400`, `404`, `409` |
| `POST /quotes/{id}/accept` | Accept quote | `200` | `409` |
| `POST /quotes/{id}/convert-policy` | Convert accepted quote | `201` policy | `409` |
| `GET /policies` | Filter by applicant, status, policy number, period | `200` paged list | `400` |
| `GET /policies/{id}` | Read policy and claim summary | `200` | `404` |
| `PATCH /policies/{id}` | Update permitted terms/status | `200` | `400`, `404`, `409` |
| `POST /policies/{id}/claims` | Register FNOL | `201` claim | `400`, `404`, `409` |
| `GET /claims` | Filter by status, policy, adjuster, loss date | `200` paged list | `400` |
| `GET /claims/{id}` | Read claim, assignment, examination | `200` | `404` |
| `PATCH /claims/{id}` | Update claim status/details | `200` | `400`, `404`, `409` |
| `PUT /claims/{id}/assignment` | Assign/reassign adjuster reference | `200` | `400`, `404`, `409` |
| `PUT /claims/{id}/examination` | Upsert examination and coverage outcome | `200` | `400`, `404`, `409` |
| `GET /reports/claims` | Claim status and financial summary | `200` report | `400` |
| `GET /reports/adjusters` | Assignment/workload metrics | `200` report | `400` |
| `GET /reports/policy-claims` | Policy-claim association report | `200` report | `400` |
| `GET /health/live` | Process liveness | `200` | `503` |
| `GET /health/ready` | Database readiness | `200` | `503` |

### 6.1 Request/response conventions

- List endpoints use `limit` 1–100 (default 25) and opaque `offset` integer pagination for the initial single-store deployment.
- Error shape: `{ "type": "https://example.invalid/problems/validation", "title": "Validation failed", "status": 400, "detail": "...", "instance": "/api/v1/...", "correlation_id": "...", "field_errors": [{"field":"...","message":"..."}] }`.
- `400` means malformed or invalid input; `404` missing resource; `409` state, uniqueness, or version conflict; `413` oversized JSON; `500` unexpected error without internal details.
- `PUT`/`PATCH` responses include `row_version` and `updated_at`; clients must send the version for mutable aggregates.
- No authentication header is required or interpreted. The deployment boundary must restrict access instead.

### 6.2 Frontend behavior

The SPA has views for Intake, Quotes, Policies, Claims, and Reports. It uses `fetch` with a 10-second abort timeout, renders server validation errors beside fields, disables submit buttons during requests, and displays correlation IDs for failures. It never stores sensitive records in `localStorage`; unsaved form state is memory-only and cleared after successful submission.

## 7. Technology and Repository Layout

```text
app/
  main.py                 # FastAPI app and static mount
  api/                    # routers and DTOs
  domain/                 # workflow services, state machines, exceptions
  repositories/           # SQLite connection, migrations, repositories
  reporting/              # bounded aggregate queries
  middleware/             # correlation ID, request timing, error mapping
  static/                 # index.html, app.js, styles.css
migrations/               # 001_initial.sql and forward migrations
scripts/                  # backup and restore verification commands
 tests/                   # API, domain, repository, and browser-contract tests
pyproject.toml
README.md
```

Dependencies are pinned by lock/export process. Runtime dependencies are FastAPI, Uvicorn, and Pydantic; development dependencies are pytest, httpx, Ruff, mypy, and coverage tooling.

## 8. Security and Data Protection

### 8.1 Explicit unauthenticated posture

The application implements no login, session, role, or authorization mechanism, as required. This is a material security limitation, not an implicit anonymous-public design. Before use with real personal, policy, or claim data, place the application behind a private network/VPN or host firewall, restrict inbound source addresses, restrict filesystem permissions to the service account, and obtain written risk acceptance. This does not provide user-level accountability; the `actor_ref` field may be supplied by the controlled operating procedure but is not trusted identity.

### 8.2 Application controls

- Validate all input with Pydantic and domain allow-lists; use parameterized SQL exclusively.
- Escape text on render; use DOM text APIs rather than injecting untrusted HTML.
- Apply a strict Content Security Policy: `default-src 'self'; script-src 'self'; style-src 'self'; connect-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'`.
- Send `X-Content-Type-Options: nosniff`, `Content-Security-Policy`, `Referrer-Policy: no-referrer`, and `Cache-Control: no-store` on record responses.
- Limit request body to 1 MiB, JSON nested depth to 10, and report page size to 100 rows.
- Do not expose SQLite, migration files, `.env`, source maps, or debug tracebacks through static serving.
- Disable FastAPI debug mode and interactive docs in controlled environments.
- Use HTTPS at the reverse-proxy boundary when traffic leaves localhost; set HSTS only when HTTPS is guaranteed.
- Keep secrets out of the application because no external credentials are required; store host/service configuration in environment variables with file permissions `0600`.

### 8.3 Privacy and audit

Contact, organization, risk, claim description, and financial fields are confidential. Audit events record operation, aggregate ID, changed-field names (not old/new sensitive values), actor reference if supplied, correlation ID, and UTC timestamp. Access logs exclude query values that may contain identifiers. Audit records are append-only at application level; filesystem permissions protect the database file. A future authenticated deployment must add real actor identity and role enforcement before internet exposure.

## 9. Non-Functional Requirements, Deployment, and Resilience

### 9.1 Quantified targets

| ID | Target | Design mechanism | Verification |
|---|---|---|---|
| NFR-PERF-01 | `p95 <= 300 ms` and `p99 <= 750 ms` for CRUD APIs at 10 requests/second and 25 concurrent users; reports `p95 <= 1,500 ms` for up to 10,000 source rows. | Indexed queries, bounded pages, one local SQLite transaction, no network integrations. | Load test with 25 virtual users and seeded 100k aggregate rows. |
| NFR-SEC-01 | Zero unauthenticated internet exposure; 100% SQL parameterization; 0 sensitive values in application logs in test scans. | Network allow-list, secure headers, input validation, log redaction, CSP. | Deployment inspection, SAST/dependency scan, log redaction tests. |
| NFR-AVAIL-01 | `99.0%` monthly availability during the declared operating window for the single host; planned maintenance excluded with 24-hour notice. | Process supervisor restart, readiness probe, backups, health checks. | Synthetic health probe every 60 seconds and monthly availability calculation. |
| NFR-COMP-01 | Retain operational/audit records for 7 years under A-06; no jurisdictional compliance claim until OQ-19 is resolved. | Configured retention procedure and protected backups. | Quarterly retention/restore review. |
| NFR-UX-01 | WCAG 2.1 AA-oriented labels, keyboard navigation, visible focus, and error association; first contentful render `<= 2 seconds` on a local 10 Mbps network. | Semantic HTML, no framework bundle, accessible form controls. | Lighthouse/accessibility scan and keyboard smoke test. |
| NFR-AUD-01 | 100% of quote, policy, claim, assignment, examination and status mutations create a timestamped audit/status-history row in the same transaction. | Transactional audit writer and mutation tests. | Automated mutation coverage and database reconciliation. |
| NFR-DATA-01 | 100% FK enforcement per connection; zero orphan records in integrity checks; duplicate claim numbers and quote-to-policy conversions rejected. | SQLite FK pragma, unique constraints, integrity job/command. | `PRAGMA foreign_key_check`, uniqueness tests, migration tests. |
| Backup/DR | RPO `<= 15 minutes`; RTO `<= 4 hours` for a single-host failure; restore verification `>= 99%` of sampled records. | WAL checkpoint, scheduled protected backup, documented restore command. | Daily restore drill and quarterly full recovery exercise. |
| Cost | Application runtime and storage target `< $50/month` on an existing controlled host; no cloud service is required by this design. | Single process and local SQLite; cost is host-dependent. | Monthly host/storage review. |

### 9.2 Deployment topology

```mermaid
flowchart LR
    user["Controlled browser user"]
    subgraph host["Restricted application host"]
        proxy["Optional local reverse proxy"]
        uvicorn["Uvicorn FastAPI process"]
        static["SPA static assets"]
        sqlite[("SQLite WAL database")]
        backup["Protected backup directory"]
        supervisor["Process supervisor"]
    end
    user -->|"Allow-listed HTTP or HTTPS"| proxy
    proxy -->|"localhost"| uvicorn
    uvicorn -->|"serves"| static
    uvicorn -->|"read/write transaction"| sqlite
    supervisor -->|"restart on failure"| uvicorn
    sqlite -->|"15-minute backup"| backup
```

Development runs `uvicorn app.main:app --reload` only with sample data. Controlled runtime uses one worker process, `--no-access-log` if access logging could expose URLs, a process supervisor, an application-owned data directory, and a separate backup directory. Multiple Uvicorn workers are prohibited while using one SQLite writer.

### 9.3 Failure and recovery behavior

| Failure | Detection | Response |
|---|---|---|
| SQLite busy/locked | Repository timeout after 5 seconds | Return `503` with correlation ID; log metric; retry only one idempotent read, never duplicate a write. |
| Corrupt/unreadable DB | Readiness check or SQLite exception | Mark not ready, stop writes, preserve file, restore latest verified backup after incident approval. |
| Process crash | Supervisor and health probe | Restart process; SQLite WAL recovery runs on open; no in-flight transaction is committed. |
| Bad migration | Startup migration failure | Fail startup, do not serve requests; restore backup and fix migration before retry. |
| Backup failure | Backup command exit code/metric | Alert within 5 minutes; retain last known-good backup; do not delete older backups. |
| Browser/network interruption | Fetch timeout or abort | Show non-success state; browser retries only safe GETs; user resubmits writes after checking record. |

## 10. Observability

| Signal | What is measured | Tool/format | SLI/SLO or threshold | Alert and action |
|---|---|---|---|---|
| Metrics | Request count, route latency, 4xx/5xx, SQLite busy errors, readiness, backup age, DB size. | Prometheus-compatible `/metrics` or structured counters; no sensitive labels. | API availability `>=99.0%`; p95/p99 targets in §9.1. | Page/operator alert at 5xx >2% for 5 minutes, readiness failure for 2 minutes, backup age >20 minutes. |
| Logs | Startup, migrations, request outcome, domain conflict, backup, restore, fatal errors. | JSON to stdout/file; correlation ID, route, status, duration, aggregate type/ID only. | 100% requests have correlation ID; no sensitive value matches in log scan. | Alert on repeated migration/fatal errors; rotate at 100 MB and retain 30 days. |
| Traces | Request span → route → domain operation → repository query timing. | OpenTelemetry-compatible local spans; SQL text parameter values redacted. | 95% of sampled requests include route and domain spans; sampling 10% normal, 100% errors. | Investigate spans over route threshold; disable export if no collector is configured. |
| Dashboards | Traffic, latency, error rate, DB lock contention, DB growth, backup age, claim/quote workflow counts. | Local dashboard or host monitoring. | Daily operator review; weekly capacity review. | Capacity alert at DB >5 GB or lock errors >10/min. |

Health endpoints perform no mutation. `/health/live` checks process responsiveness; `/health/ready` opens a read-only transaction and verifies schema version. Metrics and logs are disabled from exposing request bodies.

## 11. Scalability and Capacity

| Component | Scaling dimension | Strategy | Trigger and limits | Bottleneck and mitigation |
|---|---|---|---|---|
| SPA/API process | Concurrent requests | Keep handlers async at boundary but use short repository transactions; one Uvicorn worker. | Maintain <=25 concurrent users and <=10 write requests/s; alert at p95 >300 ms. | SQLite single-writer contention; shorten transactions and reject unbounded reports. |
| SQLite database | Rows and file size | Index lifecycle/search columns; WAL; bounded pagination; archive according to retention procedure. | Alert at 5 GB or >10 lock errors/min; operational limit 10 GB for this design. | File I/O and write serialization; upgrade to PostgreSQL before exceeding limit. |
| Reports | Result size and CPU | Aggregate in SQL, require date/status filters for expensive reports, max 100 returned rows/page. | Request timeout 10 s; source scan target <=100k rows per report. | Full scans; add indexes or precomputed summaries only after measured need. |
| Backups | Data growth and backup duration | Incremental schedule at 15 minutes plus daily full copy/checksum. | Backup must finish within 5 minutes; alert if age >20 minutes. | Disk throughput; retain 30 days local and copy to protected host when available. |
| Browser users | Active sessions | Stateless browser/API design; scale vertically only within one host. | A-01 cap 25; load test at 25 users. | No identity isolation; do not add users without access-control decision. |

Capacity estimate: at 10 requests/second for 8 hours/day, the system processes up to 288,000 requests/day. Assuming 2 KB average persisted business change and 25% write ratio, raw new business data is approximately 144 MB/year before SQLite indexes and audit history; budget 1 GB/year for audit and indexes. This is an estimate and must be validated with representative data.

## 12. Module Dependencies

| Module | Responsibility | Depends on internal modules | External dependencies | Type | Failure impact and fallback |
|---|---|---|---|---|---|
| REST routes | HTTP DTOs, status mapping, OpenAPI boundary | Intake, Quote, Policy, Claims, Reporting | FastAPI/Pydantic | Sync/in-process | Request fails with stable problem response; no direct fallback. |
| Intake | Applicant and risk assessment | Repository | SQLite | Data/sync | Intake writes fail atomically; existing records remain readable. |
| Quote | Eligibility and quote lifecycle | Intake, Repository | SQLite | In-process/data | Quote operation returns conflict/validation; no partial quote. |
| Policy | Quote conversion and policy lifecycle | Quote, Repository | SQLite | In-process/data | Conversion fails safely; accepted quote remains available. |
| Claims | FNOL, coverage validation, assignment, examination | Policy, Repository | SQLite | In-process/data | Claim is not created when policy/date invalid; existing claim remains readable. |
| Reporting | Bounded aggregates and filters | Repository | SQLite | Data/read-only | Report returns error or empty result; transactional records unaffected. |
| Repository | Connections, migrations, transactions, queries | None | Python sqlite3, filesystem | Data/library | Readiness fails on DB issue; restore procedure applies. |
| Middleware | Correlation IDs, timing, headers, exception mapping | None | FastAPI/stdlib logging | Library | Request still executes with generated ID; unexpected errors become 500. |
| Static SPA | Forms, navigation, rendering | REST routes | Browser fetch/DOM | REST | UI shows actionable error; no authoritative state held client-side. |

```mermaid
flowchart LR
    subgraph api["API Layer"]
        routes["REST routes"]
    end
    subgraph domain["Domain Layer"]
        intake["Intake module"]
        quote["Quote module"]
        policy["Policy module"]
        claim["Claims module"]
        reporting["Reporting module"]
    end
    subgraph infra["Infrastructure Layer"]
        repo["Repositories"]
        db[("SQLite")]
        log(("Structured logging"))
    end
    routes -->|"in-process"| intake
    routes -->|"in-process"| quote
    routes -->|"in-process"| policy
    routes -->|"in-process"| claim
    routes -->|"in-process"| reporting
    quote -->|"domain reference"| intake
    policy -->|"domain reference"| quote
    claim -->|"coverage lookup"| policy
    intake -->|"SQL repository"| repo
    quote -->|"SQL repository"| repo
    policy -->|"SQL repository"| repo
    claim -->|"SQL repository"| repo
    reporting -->|"read SQL"| repo
    repo -->|"transactions"| db
    routes -.->|"correlation context"| log
```

The dependency graph is acyclic. Cross-domain references are read interfaces in the domain layer; persistence is centralized in repositories, preventing modules from importing each other's SQL.

## 13. Requirements Traceability

| Requirement | Summary | Addressed in | Design element |
|---|---|---|---|
| BR-1.1.1–BR-1.1.2 | Create/retrieve applicant | §3.2, §6 | Intake module and applicant endpoints. |
| BR-1.2.1–BR-1.2.2 | Capture and validate cyber-risk data | §4, §5, §6 | Assessment JSON validation, completeness rule. |
| BR-2.1.1–BR-2.1.2 | Record eligibility and conflicts | §4, §6 | Eligibility decision and quote readiness validation. |
| BR-2.2.1–BR-2.2.3 | Prepare/review/accept quote | §3.6, §6 | Quote statuses, terms, accept endpoint. |
| BR-3.1.1–BR-3.1.2 | Convert quote to policy | §3.6, §4, §6 | Atomic conversion and unique quote FK. |
| BR-3.2.1–BR-3.2.2 | Search/view/update policy | §5, §6 | Policy indexes and versioned updates. |
| BR-4.1.1–BR-4.1.2 | Register FNOL and claim number | §3.5, §6 | Policy validity check and unique claim number. |
| BR-4.2.1–BR-4.2.3 | Assignment, examination, coverage match | §3.6, §6 | Claims module and examination endpoint. |
| BR-5.1.1–BR-5.1.3 | Operational and financial reporting | §3.2, §6, §10 | Bounded report queries and dashboards. |
| BR-6.1.1–BR-6.1.2 | Relationships and lifecycle traceability | §4, §5, §10 | FKs, status history, audit events, row versions. |
| BR-7.1.1–BR-7.1.2 | Single-page experience and feedback | §3.2, §6.2 | SPA views, fetch timeout, validation/error rendering. |
| NFR-PERF-01 | Response targets | §9.1, §11 | Indexes, bounded pages, load-test criteria. |
| NFR-SEC-01 | Protect data with no authentication | §8 | Network boundary, CSP, headers, redaction, explicit risk. |
| NFR-AVAIL-01 | Availability | §9.1–9.3 | Supervisor, health checks, backups, SLO. |
| NFR-COMP-01 | Retention/privacy posture | §5.3, §8.3, §9.1 | 7-year assumption and jurisdiction caveat. |
| NFR-UX-01 | Usable accessible SPA | §6.2, §9.1 | Semantic HTML, keyboard/focus/error targets. |
| NFR-AUD-01 | Mutation auditability | §5.2, §8.3, §9.1 | Same-transaction status/audit rows. |
| NFR-DATA-01 | Integrity and quality | §4, §5, §9.1 | FKs, constraints, validation, conflict handling. |

## 14. Architecture Decision Records

### ADR-001: Use a modular monolith
- **Status:** Accepted
- **Date:** 2026-12-17
- **Context:** The request specifies one FastAPI application, SQLite, a SPA, and no external integrations. The workflows share transactional records and the assumed load is small (A-01, BR-6.1.1).
- **Decision:** Implement one FastAPI process with explicit intake, quote, policy, claims, reporting, and infrastructure modules.
- **Options considered:** Microservices — independent scaling but unnecessary operational complexity and poor fit for SQLite; modular monolith — simple deployment and atomic cross-record transactions with clear extraction seams.
- **Consequences:** Low operational overhead and direct transactions; module boundaries must be enforced through code review and dependency tests.
- **Related:** §3, §12, BR-6.1.1.

### ADR-002: Use versioned REST JSON
- **Status:** Accepted
- **Date:** 2026-12-17
- **Context:** The only client is a single-page browser application and the required backend is FastAPI.
- **Decision:** Expose synchronous JSON resources under `/api/v1` with generated OpenAPI and standard problem responses.
- **Options considered:** GraphQL — flexible but adds schema/runtime complexity; server-rendered forms — less separation and weaker SPA fit; REST — clear resource actions and native FastAPI support.
- **Consequences:** Simple browser integration and future versioning; clients must handle resource-specific `409` conflicts.
- **Related:** §6, §9.1.

### ADR-003: Use normalized SQLite with WAL and foreign keys
- **Status:** Accepted
- **Date:** 2026-12-17
- **Context:** SQLite is mandated; insurance records require referential integrity, atomic updates, and searchable lifecycle data.
- **Decision:** Use normalized relational tables, explicit indexes, FK enforcement, WAL, busy timeout, and migration files.
- **Options considered:** JSON-only SQLite — faster initial modeling but weak referential integrity; SQLite normalized schema — stronger integrity and reporting with manageable complexity; PostgreSQL — better concurrency but violates the stated technology constraint.
- **Consequences:** Suitable for A-01 and local deployment; single-writer and file-size limits require migration to a server database before scale increases.
- **Related:** §5, §9, §11.

### ADR-004: Treat no authentication as a deployment restriction, not public access
- **Status:** Accepted
- **Date:** 2026-12-17
- **Context:** Authentication is explicitly out of scope while the data includes contact, risk, policy, and claim information (NFR-SEC-01, A-05).
- **Decision:** Implement no auth code, but require private network/host restrictions, secure headers, redaction, and written risk acceptance.
- **Options considered:** Add basic auth — improves access control but violates the requested scope; expose anonymously — satisfies mechanics but creates unacceptable data exposure; controlled boundary — honors scope while limiting exposure.
- **Consequences:** No user-level accountability or authorization; real operational use remains conditional on compensating controls and later identity design.
- **Related:** §8, §9.1, Risk R-01.

### ADR-005: Store money as integer minor units
- **Status:** Accepted
- **Date:** 2026-12-17
- **Context:** Premium and loss values require exact comparisons and aggregation; no pricing formula or currency model was supplied (A-02, BR-2.2.1).
- **Decision:** Store `premium_minor` and loss fields as non-negative SQLite integers with one configured currency.
- **Options considered:** Floating-point decimal — simple but rounding errors; SQLite REAL — unsuitable for exact financial totals; integer minor units — exact and portable.
- **Consequences:** Reliable arithmetic; currency changes require an explicit configuration/schema decision.
- **Related:** §4, §5.3, §6.

### ADR-006: Run one Uvicorn worker per SQLite file
- **Status:** Accepted
- **Date:** 2026-12-17
- **Context:** SQLite serializes writes and multiple application workers increase lock contention while not improving write capacity (A-01, NFR-PERF-01).
- **Decision:** Use one worker process supervised for restart; scale vertically within the initial capacity and migrate storage before horizontal scale.
- **Options considered:** Multiple Uvicorn workers — more concurrency but higher SQLite contention; one worker — predictable writes and simpler recovery; PostgreSQL plus multiple workers — scalable but outside the mandated stack.
- **Consequences:** Clear capacity ceiling and simple operations; a future database migration is the scale-out path.
- **Related:** §9.2, §11.

## 15. Risks, Delivery Sequence, and Operational Acceptance

### 15.1 Risks and mitigations

| ID | Risk | Impact | Mitigation |
|---|---|---|---|
| R-01 | No authentication exposes sensitive data if the network boundary is misconfigured. | Critical | Private binding/allow-list, firewall review, no internet route, explicit acceptance, security test. |
| R-02 | Undefined eligibility/rating/status rules produce inconsistent business outcomes. | High | Keep rules/configuration explicit, use assumption-based initial states, obtain business decisions before production. |
| R-03 | SQLite write serialization limits concurrency. | High | A-01 capacity gate, load test, short transactions, migration trigger at 10 lock errors/min or 25 users. |
| R-04 | Undefined retention/jurisdiction creates compliance risk. | High | Apply provisional 7-year retention only as an assumption; legal/compliance review before real data. |
| R-05 | Browser retries could duplicate writes. | Medium | Do not automatically retry writes; use unique constraints and row versions. |
| R-06 | Backup copied during a write may be inconsistent. | High | SQLite backup API/checkpoint procedure, checksums, daily restore verification. |

### 15.2 Delivery sequence

1. Create migration and repository transaction foundation; verify FK/WAL settings.
2. Implement applicant and assessment flows, then quote and policy lifecycle rules.
3. Implement claims validation, assignment, examination, history, and audit writes.
4. Implement bounded reports and SPA views with accessible error handling.
5. Add security headers, network deployment boundary, health/metrics/logging, backups, and restore drill.
6. Run API contract, state-transition, integrity, accessibility, load, backup/restore, and security scans against the numeric targets in §9.1.

### 15.3 Operational acceptance gates

- No internet-routable listener; host firewall/allow-list evidence exists.
- All BRD capabilities have API and SPA coverage; traceability table is complete.
- `foreign_key_check` is clean and migration rollback/forward behavior is documented.
- Load test meets API/report latency at 25 users and 10 requests/second.
- Backup age remains below 15 minutes and a restore drill meets 4-hour RTO.
- Security scan finds no sensitive values in logs and no SQL interpolation.
- Business owner resolves the BRD open questions affecting rating, statuses, retention, and operating context.

## 16. Glossary

| Term | Meaning |
|---|---|
| FNOL | First Notice of Loss, the initial registration of a claim. |
| Applicant | Organization or policyholder seeking/holding coverage. |
| Quote | Proposed coverage and pricing terms before policy conversion. |
| Policy | Issued coverage record with period, limits, deductible, and premium. |
| Claim | Reported loss associated with a policy. |
| Adjuster | Claims handler reference assigned to investigate a claim. |
| Row version | Integer optimistic-concurrency token returned with mutable records. |
| Minor unit | Smallest configured currency unit used for exact integer money storage. |

**End of Technical Specification Document**
