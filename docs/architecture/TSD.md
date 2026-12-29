# Workers' Compensation Insurance Management Web Application: Technical System Design (TSD)

## 1. Introduction & Context

This Technical System Design specifies the architecture for a Workers' Compensation Insurance Management web application. The solution addresses business requirements from the upstream Business Requirements Document (BRD) and the detailed User Stories, focusing on employer onboarding, employee/role management, payroll-based premium calculation, workers' compensation policy administration, and workplace injury claim registration.

**Target Stakeholders:** Employers (SMBs), Insurance Administrators, Developers, Regulators/Auditors

**Scope:** Employer and employee data entry, premium calculation, policy lifecycle, claim flows, secure authentication, audit logging, and web-based interaction. Out-of-scope: payment gateways, advanced claim adjudication, external system integrations, native mobile apps, and AI features.

---

## 2. Technology Stack & Constraints

| Layer         | Technology / Pattern         | Rationale                        |
|--------------|-----------------------------|-----------------------------------|
| Backend      | Python 3.11+, FastAPI        | Async, type-safe, rapid dev      |
| Database     | SQLite                       | Embedded, file-based, agile dev  |
| Frontend     | Single-page HTML/JavaScript  | Responsive UI, SPA, wide support |
| Auth         | Backend (FastAPI session/JWT)| Minimal viable, extensible       |
| Deployment   | Self-hosted/Cloud VM         | No managed service constraint    |
| Audit Log    | SQLite table, long retention | Regulatory compliance            |

**Key Constraints:**
- **Database:** Use SQLite exclusively (no external DB)
- **Platform:** Python 3.11+, FastAPI
- **Frontend:** HTML/JavaScript SPA (desktop/tablet/mobile)
- **Auth:** Minimum viable user+password and role-based control
- **Compliance:** Audit records retained ≥7 years; all actions logged
- **Data Retention:** Payroll and claim history ≥5 years
- **Accessibility:** WCAG 2.1 AA compliance
- **Performance:** 95% actions <2s latency, moderate SMB load

---

## 3. Architecture Overview

The system follows a modular microservice-inspired layout, but is implemented as a monolithic FastAPI app for simplicity and SQLite compatibility.

### Main Components
- **Employer, Employee, Payroll, Policy, Claim, User Management**: Core CRUD and business logic entities
- **Premium Calculator Engine**: Rates configuration, formula enforcement
- **Authentication & Authorization**: User management, access control
- **Policy Admin & Lifecycle**: Issuance, renewal, termination workflows
- **Claim Registration & Tracking**: Intake, status management
- **Audit Logging**: All actions recorded for regulatory requirements
- **SPA Frontend**: Responsive UI, accessible, interacts via REST APIs

### Key Architectural Decisions (See ADRs)
- Monolithic FastAPI backend for deployment simplicity
- Single SQLite DB for all persisted data
- RESTful OpenAPI 3.0+ endpoints
- SPA frontend for multi-device access

### System Architecture Diagram

```mermaid
flowchart TD
  subgraph app["Workers' Comp Insurance Web App"]
    spa["SPA Frontend (HTML/JS)"]
    backend["FastAPI Backend"]
    db["SQLite DB"]
    auth["Auth & Roles"]
    admin["Admin Interfaces"]
    employer["Employer CRUD"]
    employee["Employee CRUD"]
    payroll["Payroll CRUD & History"]
    premium["Premium Calculator"]
    policy["Policy Admin"]
    claim["Claim Intake & Tracking"]
    audit["Audit Log"]
  end

  spa <--> backend
  backend --> auth
  backend <--> db
  backend --> employer
  backend --> employee
  backend --> payroll
  backend --> premium
  backend --> policy
  backend --> claim
  backend --> admin
  backend --> audit

  auth --> admin
  employer --> employee
  employee --> payroll
  payroll --> premium
  premium --> policy
  policy --> claim
  claim --> audit
  admin --> audit
```
---

## 4. Component & Module Breakdown

### 4.1 Backend (FastAPI)
- **Employer Module:** Registration, profile management, FEIN/EIN uniqueness validation, per-user data isolation
- **Employee Module:** CRUD for employee records, classification codes validation (NCCI/State), ties to employer
- **Payroll Module:** Entry/history of payrolls per employee, period validation, ≥5-year retention
- **Premium Engine:** Configurable admin rates, (payroll × rate)/100 formula, administrative override, audit trail for all calculations
- **Policy Module:** Policy request, issuance, renew/terminate actions, automatic status transitions, eligibility enforcement
- **Claims Module:** Intake structured form, employee/incident details, lifecycle status state machine (editable → review → locked)
- **User/Auth Module:** User registration, login, password hash, two roles (employer, admin), session/JWT-based authentication middleware
- **Audit Logging:** Write-once logs for every create/update/delete or workflow action, covering data changes, auth, premium, policies, claims

### 4.2 Frontend (SPA HTML/JavaScript)
- **Single-Page Layout:** Dynamic routing, minimal page reload, responsive UX across devices
- **Views/Panels:** Employer registration, dashboard, employee & payroll management, policy view/renew/terminate, claims registration/tracking
- **Accessibility:** WCAG 2.1 AA compliant markup, full keyboard navigation, screen reader-friendly
- **Error Handling:** Inline alerts, confirmation dialogs, actionable error messages per user stories

### 4.3 Database (SQLite)
- **Tables:** Employer, Employee, Payroll, Policy, Claim, User, AuditLog, RateTable
- **Constraints:** FEIN/EIN unique in Employer, referential integrity, foreign keys enforced
- **Retention & Archival:** Payroll ≥5y, AuditLog ≥7y; no auto-truncation; purge tools for admin only with audit

### 4.4 Admin Interfaces
- **Web-based Tools:** Rate editing, policy review, claim adjudication, audit log inspection
- **Security:** Role checks, extra access logging for privileged/admin actions

### 4.5 Integration (Intra-app only)
- No external integrations; all flows are homed within the FastAPI app and SQLite DB.

---
## 5. Data Model Definitions

| Entity     | Fields / Description                                                                                               |
|------------|--------------------------------------------------------------------------------------------------------------------|
| Employer   | EmployerID (PK), LegalName, FEIN/EIN (unique), Address, ContactPerson, Email, CreatedAt, UpdatedAt                 |
| Employee   | EmployeeID (PK), EmployerID (FK), Name, JobTitle, ClassificationCode, CreatedAt, UpdatedAt                         |
| Payroll    | PayrollID (PK), EmployerID (FK), EmployeeID (FK), PeriodStart, PeriodEnd, PayrollAmount, EnteredAt                 |
| Policy     | PolicyID (PK), EmployerID (FK), CoveragePeriodStart, CoveragePeriodEnd, Premium, Status, IssuedDate, TermDate      |
| Claim      | ClaimID (PK), EmployerID (FK), EmployeeID (FK), IncidentDate, Description, Status, CreatedAt, UpdatedAt            |
| User       | UserID (PK), EmployerID (FK, nullable for admins), Username, PasswordHash, Role (employer, admin), LastLogin       |
| AuditLog   | ActionID (PK), UserID (FK), Timestamp, ActionType, Entity, EntityID, Details (JSON/text), IPAddress                |
| RateTable  | RateID (PK), ClassificationCode, EffectiveDate, Rate, UpdatedBy (UserID), UpdatedAt                                |

---
### Key Relationships & Domain Events
- Employer ↔ Employee (1:N), Employee ↔ Payroll (1:N), Employer ↔ Policy (1:N), Policy ↔ Claim (1:N, via Employee), Employer/User (1:N)
- Events: Registration, Payroll entry, Premium calculation, Policy issued/renewed/terminated, Claim intake/edit/status update, User login/logout, Rate table edits, Audit log entries

---
## 6. Main API Endpoints (Sample, OpenAPI 3.0+)

- `POST /api/employers/register` — Employer onboarding
- `GET/PUT /api/employers/profile` — Employer profile view/edit
- `POST/PUT/DELETE /api/employees/` — Employee CRUD per employer
- `POST/GET /api/payroll/` — Payroll entry and fetch
- `GET /api/premiums/` — Current calculated premium with snapshot details
- `POST /api/policies/request` — Policy issuance request
- `PUT /api/policies/{id}/renew|terminate` — Policy lifecycle actions
- `POST/GET /api/claims/` — Claim registration, query by employer/policy
- `GET /api/auditlogs/` — Admin-only audit log view
- `POST /api/auth/login` — User login (session/JWT)
- All endpoints: role-based middleware enforcement, input/output validation, error codes per user stories

---

## 7. Non-Functional Requirements (NFRs)

| NFR ID | Requirement | Value/Criteria | Source |
|--------|---------------------------------------------------------------|-------------------------------------------|--------|
| NFR-1  | Uptime guarantee (business hours)                            | ≥99% on weekdays 8am-6pm                  | BRD     |
| NFR-2  | Data encryption                                              | AES-256 at rest for SQLite file + backups  | BRD     |
| NFR-3  | Full audit logging for all critical actions                   | All create/update/delete + auth, 7y min    | BRD     |
| NFR-4  | Responsive SPA for all device sizes, WCAG 2.1 AA accessibility| Mobile/Tablet/Desktop, screen reader OK    | BRD     |
| NFR-5  | Action performance                                           | 95% actions <2s under SMB load (<50 users) | User/BRD|
| NFR-6  | Data retention (payroll/history/audit)                       | Payroll 5y, Audit 7y, Claim 5y            | BRD     |
| NFR-7  | Privacy, role-based visibility                               | Employer/admin scoped; multi-tenant guard  | BRD     |
| NFR-8  | Technology/stack adherence                                   | Python 3.11+, FastAPI, SQLite, SPA only    | BRD     |

---
## 8. Observability

| Signal/Metric         | Source/Scope                   | SLI/SLO                                       | Dashboard/Alert             |
|----------------------|-------------------------------|-----------------------------------------------|-----------------------------|
| Request Latency      | FastAPI, all critical endpoints| p95 < 2s per action (NFR-5)                   | API health                  |
| Uptime               | Backend, SPA                   | ≥99% 8am-6pm weekdays (NFR-1)                 | Status, web pings           |
| Auth Failures        | Auth endpoint                  | Zero unauth access, log all denied attempts   | Security alerts             |
| DB Errors            | CRUD/Audit/Calc modules        | 0 unhandled DB exceptions                     | Error logs                  |
| Audit Log Volume     | Admin & system actions         | 100% actions recorded, never truncated        | Compliance dashboard        |
| Payroll/Claim Throughput| Payroll & Claims endpoints  | Alerts if claim intake < historical average    | Ops dashboard               |
| Accessibility Errors | SPA (frontend)                 | 100% critical errors fixed pre-launch         | DevOps/a11y dashboard       |

**Instrumentation:** Python logging for backend; frontend JS error logging; audit logs as compliance records; Prometheus exporter optional.

**Alerting:**
- Uptime < 99% or repeated 5xx responses → API/ops alert
- Auth failures spike or unauthorized access → Security alert
- Audit log writing fails → Immediate compliance blocker

---
## 9. Scalability & Capacity

| Component            | Scaling Approach / Limit                  | Expected Volumes / Growth      |
|----------------------|-------------------------------------------|-------------------------------|
| SQLite DB            | Single-instance, file-based; up to ~20k records/module | 1-10 employers/100-500 employees typical |
| FastAPI Server       | Runs single-process per VM; horizontal scaling not native | Up to 50 concurrent users    |
| SPA Frontend         | Static host; client scaling (web/CDN)     | Unlimited read ops            |
| Audit Log            | Retain all events ≥7y; periodic offload/archive | May grow large (GBs over years) |
| Payroll/Claims       | Up to 500 claims, 1000 payrolls/yr/employer | Low/SMB usage pattern         |

**Notes:**
- For >20k records/large multi-tenant, migration to PostgreSQL recommended (see ADR)
- All data modules capped by SQLite's performance and file size limits (~140 TB theoretical; practical ≈5-10 GB per deployment)

---

## 10. Module Dependencies

### 10.1 Dependency Table

| Module              | Depends On           | Notes                                            |
|---------------------|---------------------|--------------------------------------------------|
| Employer            | Auth                | FEIN/EIN, user isolation                         |
| Employee            | Employer            | CRUD tied to employer, classification codes       |
| Payroll             | Employee, Employer  | Periodic/payroll validation, links to employees   |
| Premium Calculator  | Payroll, RateTable  | Calculations require payroll + classification     |
| Policy              | Employer, Premium   | Eligibility/snapshot, premium payment             |
| Claim               | Employee, Policy    | Only valid for active policy/employees           |
| User/Auth           | None                | Foundation: all other modules                    |
| Audit Log           | All modules         | All actions must log to audit trail              |
| RateTable           | Admin, Premium      | Admin-only edits, sets calculator inputs         |
| Admin               | User/Auth           | Admin role from User, manages other modules      |

### 10.2 Dependency Diagram

```mermaid
(see below)
```

## 11. Architecture Decision Records (ADRs)

### ADR-001: FastAPI Monolith vs Microservices
- **Status:** Accepted (2026-12-29)
- **Context:** Need rapid, maintainable dev with Python 3.11+, SQLite, SPA frontend
- **Decision:** Implement monolithic FastAPI app; all modules operate within one process
- **Options considered:** Microservices (adds complexity, SQLite unsuitable), Modular monolith (chosen)
- **Consequences:** Agile dev, simple deploy, no separate services; must eventually refactor for high scale

### ADR-002: SQLite Database Selection
- **Status:** Accepted (2026-12-29)
- **Context:** Small/medium business, easy setup, no external DB constraint
- **Decision:** Use SQLite for all persisted storage (audit, payroll, claims, policies)
- **Alternatives:** PostgreSQL (future scalable), MySQL, cloud DB
- **Trade-off:** Embedding makes setup easy, but limited scaling and concurrency; migration path to PostgreSQL recommended

### ADR-003: Audit Logging Implementation
- **Status:** Accepted (2026-12-29)
- **Context:** Compliance for all critical actions; long-term retention, write-once/read-only
- **Decision:** Use dedicated SQLite table with event type, data/JSON details, user info, timestamp
- **Alternatives:** Log file, external SIEM, messaging bus
- **Trade-off:** Keeps compliance in database; future migration needed for high volume

### ADR-004: SPA Frontend Pattern
- **Status:** Accepted (2026-12-29)
- **Context:** Responsive, accessible UX on web; no mobile app requirement
- **Decision:** Pure SPA using HTML/JavaScript, dynamic panels/views
- **Alternatives:** SSR, multi-page, native apps
- **Trade-off:** Client-driven UX, fast navigation, minimal reloads; some complexity for session management

### ADR-005: Authentication & Security Model
- **Status:** Accepted (2026-12-29)
- **Context:** Minimum viable login/role, strict audit, privacy
- **Decision:** Backend auth with session/JWT, role enforcement, password hash, isolation of employer/admin data
- **Alternatives:** OAuth, SAML, MFA (future)
- **Trade-off:** Simple, extensible; not as secure as full IAM solution; can upgrade later

---
## 12. References & Compliance Notes

- Upstream BRD and User Stories (2026-12-29)
- Regulatory drivers: US workers' comp standards, audit retention, WCAG accessibility
- Open questions: classification table source, risk rate default, claim time window, advanced notification, multi-factor auth
- All open questions must be resolved prior to production go-live

---
## Appendix: Complete Module Dependency Diagram

```mermaid
flowchart TD
  subgraph app["Workers' Comp Insurance Web App"]
    spa["SPA Frontend (HTML/JS)"]
    backend["FastAPI Backend"]
    db["SQLite DB"]
    auth["Auth & Roles"]
    admin["Admin Interfaces"]
    employer["Employer CRUD"]
    employee["Employee CRUD"]
    payroll["Payroll CRUD & History"]
    premium["Premium Calculator"]
    policy["Policy Admin"]
    claim["Claim Intake & Tracking"]
    audit["Audit Log"]
  end

  spa <--> backend
  backend --> auth
  backend <--> db
  backend --> employer
  backend --> employee
  backend --> payroll
  backend --> premium
  backend --> policy
  backend --> claim
  backend --> admin
  backend --> audit

  auth --> admin
  employer --> employee
  employee --> payroll
  payroll --> premium
  premium --> policy
  policy --> claim
  claim --> audit
  admin --> audit
```
---
