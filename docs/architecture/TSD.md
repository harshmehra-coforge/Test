# Technical System Design (TSD)

## 1. Overview

This document defines the production-ready technical architecture for the Workers' Compensation Insurance Management web application. The solution enables employer onboarding, employee classification, payroll-based premium calculation, policy lifecycle management, and injury claim registration, aligned with US regulatory requirements. The design leverages Python 3.11+, FastAPI, SQLite, and a SPA HTML/JavaScript frontend. All content is grounded in referenced business and user requirements.

### 1.1 Scope & Context
- Primary workflows: employer onboarding, account/security, employee management, payroll input/premium calculation, policy admin, claim registration & status
- Delivery channels: Single Page Application (SPA, HTML/JS, WCAG 2.1 AA compliant), backend APIs (FastAPI)
- Data persistence: SQLite (single-node, persistent, file-backed)

### 1.2 Key Assumptions
- A-01: Single-tenant, single-region deployment (scalable to 25+ employers w/ 1000 employees each)
- A-02: SQLite performance/ACID compliance is sufficient for projected capacity and concurrency
- A-03: All regulatory class codes, premium rates, and required fields will be pre-configured at deployment (per BA/BRD)
- A-04: Only modern browsers targeted (Chrome, Firefox, Edge, Safari)

### 1.3 References
- [1] BA-dynamic-agent/BRD.md (Business Requirements Document)
- [2] PO-dynamic-agent/USER_STORIES.md (User Stories)

---

## 2. Solution Architecture

### 2.1 System Architecture Diagram

The following diagram illustrates the core components and their interactions:

```mermaid
flowchart TD
    UI["SPA UI"] --> API["Backend API"]
    API --> Auth["Auth/RBAC"]
    API --> Employer["Employer Service"]
    API --> Employee["Employee Service"]
    API --> Payroll["Payroll Service"]
    API --> Policy["Policy Service"]
    API --> Claim["Claims Service"]
    Employer --> DB["SQLite DB"]
    Employee --> DB
    Payroll --> DB
    Policy --> DB
    Claim --> DB
    Auth --> DB
    API --> Obs["Observability (audit/log)"]
    Obs --> DB
```

**Diagram Key:**
- SPA UI: Single-Page Application frontend, HTML/JS
- Backend API: FastAPI service layer for REST endpoints
- Auth/RBAC: Authentication and Role-Based Access Control subsystem
- Service modules: Employer, Employee, Payroll, Policy, Claims as modular backend business logic
- SQLite DB: File-backed persistent storage
- Observability: Audit, logs, metrics collection

**Interaction Flow:**
- SPA UI interacts with Backend API via HTTP REST endpoints (JSON)
- API implements authentication/authorization (RBAC) for all sensitive actions
- Service modules encapsulate entity business logic and communicate with DB
- Observability module logs all required actions for audit and monitoring

### 2.2 Component Overview

**Browser SPA (HTML/JS):**
- Employer onboarding, employee CRUD, payroll entry, policy admin, claim registration UI
- Client-side validation, routing, session management; meets WCAG 2.1 AA

**FastAPI Backend:**
- Implements REST endpoints for all workflows (per PO stories/BRD)
- Authenticates/authorizes users; enforces RBAC
- Business logic for payroll/premium, policy, claim workflows
- Audit logging and error handling per NFRs

**SQLite DB:**
- Persistence for all entities: Employer, Employee, Payroll, Policy, Claim, User, Rate, Audit Log
- FEIN uniqueness (employer), indexed fields; classification/rates pre-loaded
- Data lifecycle meets retention and compliance requirements

---

## 3. Data Model

### 3.1 Entity Definitions

| Entity      | Key Fields                                                                                   |
| ----------- | ------------------------------------------------------------------------------------------- |
| Employer    | Legal Name, FEIN (unique), Address, Contact Name, Email, Phone, Account Status              |
| Employee    | Full Name, Hire Date, Classification Code, DOB, Wage Type, Active Status, Employer FK       |
| Payroll     | Employer FK, Reporting Period, Classification Code, Gross Payroll                           |
| Policy      | Policy Number, Employer FK, Status, Effective/Expiry Dates, Premium                         |
| Claim       | Claim ID, Employee FK, Incident Date/Time, Location, Injury Description, Medical Provider, Status |
| User        | Username, Password Hash, Role, Employer FK                                                  |
| Rate        | Classification Code, Rate Per $100 Payroll, Effective Dates                                 |
| AuditLog    | Event Type, Timestamp, User, Entity, Action, Status, Details                                |

### 3.2 Database Schema Highlights

- FEIN is indexed and unique in Employer table
- Classification codes validated against Rate table
- Claims link to Employee, Policies link to Employer
- SQLite is file-backed; periodic backup recommended (see ADRs)

---

## 4. API & Component Design

### 4.1 APIs (FastAPI)

**Endpoints (all JSON):**
- /auth/register | POST | Register employer/user (FEIN uniqueness, password hashing)
- /auth/login | POST | Authenticate (RBAC, session/token)
- /employer | GET/PUT | Get/update employer info
- /employee | GET/POST/PUT/DELETE | Employee CRUD
- /payroll | GET/POST | Payroll entry, reporting period validation
- /premium | GET | Premium calculation breakdown (by employer, class, period)
- /policy | GET/POST/PUT | Policy lifecycle workflows, admin override
- /claim | GET/POST | Injury claim registration/status
- /audit | GET | Log events for compliance/audit

### 4.2 SPA Component Design

- UI built with modular JS (or a framework such as Vue/React if chosen, but vanilla JS valid and default)
- Route-based navigation for onboarding, employee, payroll, policy, claims
- Role/permissions enforced client-side (mirrored with backend)
- Accessibility: All forms, views, error feedback, keyboard navigation; meets WCAG 2.1 AA

---

## 5. Non-Functional Requirements (NFRs)

| NFR ID      | Requirement                             | Metric/Value                   |
|-------------|------------------------------------------|-------------------------------|
| BR-NFR.1    | Supported employer accounts              | 25 concurrent                  |
| BR-NFR.1a   | Max employees per employer               | 1,000                         |
| BR-NFR.2    | Supported browsers                       | Chrome, Firefox, Edge, Safari  |
| BR-NFR.3    | Accessibility standard (frontend)        | WCAG 2.1 AA                    |
| BR-NFR.4    | API/page response time                   | < 2 seconds p95                |
| BR-NFR.5    | Data durability                          | Persistent in SQLite, nightly backup |
| BR-NFR.6    | Security: Passwords                      | Bcrypt or Argon2, no plaintext |
| BR-NFR.7    | Security: RBAC enforcement               | Roles enforced for all mod ops |
| BR-NFR.8    | Auditability                             | All sensitive actions logged    |

---

## 6. Observability

### 6.1 Signals Table

| Signal            | Type      | SLI/SLO                        | Alerts           | Dashboard Notes                        |
|-------------------|-----------|-------------------------------|------------------|-----------------------------------------|
| login_success     | Log       | Auth success rate >99%        | <97% last hour   | User/account login trends              |
| login_fail        | Log       | Unexpected spikes              | >5/min           | Alert per brute force rules            |
| premium_calc_time | Metric    | p99 <2s                       | >2s p99          | Payroll/premium latency                |
| api_error_count   | Log       | <1% failed API responses      | >5/min           | Errors by endpoint, severity           |
| claim_submit      | Audit Log | All claim events logged        | Missing events   | Claims/reporting funnel                |
| employer_reg      | Audit Log | All employer onboardings       | Drop in volume   | Weekly/monthy trends                   |
| access_violation  | Log       | Unauthorized op tracked       | >=1 event        | Security filter, compliance dashboard  |

### 6.2 SLO Alignment
- All per NFRs above. Alerts required for API error, auth failures, missed audit event anomaly.
- Prometheus/OpenTelemetry recommended for metric collection (config in FastAPI).

---

## 7. Scalability & Capacity

### 7.1 Scalability Table

| Component         | Scaling Mechanism         | Capacity Trigger / Limit           |
|-------------------|--------------------------|------------------------------------|
| FastAPI           | Process/thread pool       | 100 RPS (default); can horizontally scale with Uvicorn/gunicorn |
| SQLite DB         | File-backed, single node  | ~10K employers, 10M rows; performance drops after 100 tps |
| SPA Frontend      | Browser-based             | Unlimited by backend (subject to API scaling)
| API endpoints     | Server process            | 50 concurrent API reqs (default async)

- SQLite: node-limited; scale-up approach. For RPS >100 or stateful multi-instance, consider PostgreSQL.
- SPA: Stateless, minimal backend load.

---

## 8. Module Dependencies

### 8.1 Dependency Table

| Module           | Depends On             | Notes               |
|------------------|-----------------------|---------------------|
| UI SPA           | Backend API           | Auth, CRUD, Data    |
| Backend API      | SQLite DB, Auth       | Business logic      |
| Auth/RBAC        | User/Employer Table   | Security, session   |
| Payroll Service  | Employee, Rate, Payroll| Calc, validation    |
| Policy Service   | Employer, Payroll, Policy | Workflow, rules  |
| Claims Service   | Employer, Employee    | Linked operations   |
| Observability    | All modules           | Audit, logging      |

### 8.2 Module Dependency Graph

```mermaid
flowchart TD
    UI["SPA UI"] --> API["Backend API"]
    API --> Auth["Auth/RBAC"]
    API --> Employer["Employer Service"]
    API --> Employee["Employee Service"]
    API --> Payroll["Payroll Service"]
    API --> Policy["Policy Service"]
    API --> Claim["Claims Service"]
    Employer --> DB["SQLite DB"]
    Employee --> DB
    Payroll --> DB
    Policy --> DB
    Claim --> DB
    Auth --> DB
    API --> Obs["Observability (audit/log)"]
    Obs --> DB
```

---

## 9. Architecture Decision Records (ADR)

### ADR-001: Tech Stack Selection
**Status:** Accepted (2026-12-29)
**Context:** Simplicity, maintainability, and speed are critical. Python 3.11+, FastAPI, SQLite, and a SPA (HTML/JS) frontend address all scope and NFRs efficiently for projected scale.
**Decision:** Adopt Python 3.11+, FastAPI for backend, SQLite (file-backed, single-node) for storage, plain JS SPA for frontend.
**Options:**
- SQLite (Chosen): Portable, ACID, sufficient for requirements
- PostgreSQL (Rejected): Overkill for projected usage; more ops overhead
- Flask/Other Python web (Rejected): Less type safety, slower dev
**Consequences:**
- Easy local and cloud deployment
- Limited for horizontal scale—PostgreSQL required for >10K entities or multi-node

### ADR-002: FEIN Uniqueness & Validation
**Status:** Accepted (2026-12-29)
**Context:** Regulatory practice and fraud risk require unique, validated Federal Employer Identification Number per employer account.
**Decision:** FEIN field, unique constraint + pre-insert validation at API and DB, validated format logic per user stories.
**Options:**
- Application + DB constraint (Chosen)
- Application-only (Rejected): Race conditions possible
**Consequences:**
- Prevents duplicates/errors, as required
- Unique error feedback enforced at all levels

### ADR-003: Password Security / Auth
**Status:** Accepted (2026-12-29)
**Context:** Security is mandatory. Passwords must not be stored plaintext; RBAC is required for all modules.
**Decision:** Hash passwords with bcrypt/argon2, store only salt+hash; adopt FastAPI security modules. Session-based or token-based auth per FastAPI recommendations. Role-based access for all sensitive endpoints.
**Options:**
- Hashing (Chosen): Industry standard
- Plaintext (Rejected): Fails NFRs, non-compliant
**Consequences:**
- Meets security/audit standards; supports regulatory compliance, extensible for MFA/future auth

### ADR-004: Observability & Logging
**Status:** Accepted (2026-12-29)
**Context:** Regulatory and auditability requirements mandate logging all sensitive actions/changes, with operational metrics for errors/performance.
**Decision:** Implement audit log table, log all entity changes, failed/succeeded logins, and RBAC events. Integrate OpenTelemetry/Prometheus for metrics.
**Options:**
- Application+DB logging (Chosen)
- File-only (Rejected): Not queryable, prone to loss
**Consequences:**
- Enables monitoring, alerting, audit support with dashboards/alerts as specified

### ADR-005: Accessibility Compliance (SPA)
**Status:** Accepted (2026-12-29)
**Context:** App must be usable by all, per WCAG 2.1 AA; users may have accessibility needs.
**Decision:** Adhere to WCAG 2.1 AA in all UI/UX, enforce during dev and testing; semantic HTML, ARIA where needed, keyboard navigation.
**Options:**
- Compliant UI (Chosen): Broader reach, risk reduction
- Ignoring standards (Rejected): Non-compliance, legal/audit risk
**Consequences:**
- Ensures auditability, opens access, reduces regulatory risk

### ADR-006: Periodic Backup Approach
**Status:** Accepted (2026-12-29)
**Context:** Data loss risk; SQLite file-based backup necessary
**Decision:** Advise/note nightly or periodic file-level backup for production deployments (rsync/cron/managed service as per hosting environment)
**Options:**
- Nightly backup (Chosen)
- Real-time replica (Rejected: out of scope, SQLite constraints)
**Consequences:**
- Meets basic durability NFR
- Out of scope for automated failover, but path to scale-up provided

### ADR-007: SPA Framework Choice
**Status:** Accepted (2026-12-29)
**Context:** Simplicity/vanilla JS default; can adopt Vue.js/React if complexity/scale grows
**Decision:** Default to plain HTML/JS; if team chooses, substitute a mainstream SPA framework.
**Options:**
- Plain/spa JS (Chosen)
- Vue/React (Optional, if justified)
**Consequences:**
- Maintains approachability, reduces ops lock-in

### ADR-008: Regulatory Data Seeding
**Status:** Accepted (2026-12-29)
**Context:** Classification/rate data, and field-level compliance, are necessary on initial deployment
**Decision:** Requires one-time migration script/run to load all core NCCI/state class codes, rates, and regulatory-required fields; included in setup checklist.
**Options:**
- Seed data (Chosen, startup script/migration)
- Manual entry (Rejected: error-prone)
**Consequences:**
- Ensures operational readiness, prevents schema/setup blockers

---
