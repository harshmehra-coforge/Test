# Technical System Design (TSD): Workers’ Compensation Insurance Management Web Application

## 1. Executive Summary, System Scope & Objectives

This document presents the technical architecture and system design for the Workers’ Compensation Insurance Management web application, developed as part of a complete SDLC flow. The solution is aligned to the business requirements (BRD) and product owner stories, supporting employer onboarding, employee classification, payroll-based premium calculation, policy lifecycle administration, and workplace injury claim registration/tracking. The application leverages Python 3.11+, FastAPI for backend services, SQLite for persistent storage, and a responsive single-page HTML/JavaScript frontend.

### System Scope
- Employer onboarding and account creation
- Employee/job classification management (with NCCI code compliance)
- Payroll-based premium calculation and audit
- End-to-end policy lifecycle: issuance, endorsement, renewal, cancellation
- Workplace injury claim registration and status tracking

### Objectives
- Automate compliance and streamline insurance workflows
- Ensure security, auditability, and data integrity
- Provide responsive, user-centric interfaces across all major modules
- Enable accurate risk and premium calculation for regulatory compliance

---

## 2. Functional Overview & Workflow Mapping

The platform is segmented into five core functional modules with corresponding user flows:

1. **Employer Onboarding:** Registration with EIN validation, error handling for duplicates/incomplete data, secure email confirmation.
2. **Employee Classification:** Management of employee/job class data with NCCI codes and payroll amounts; validation for code uniqueness and compliance.
3. **Premium Calculation:** Real-time computation of premiums (sum-product formula) using payroll and class rates; supports rate table updates and audit triggers.
4. **Policy Administration:** Issuance after underwriting approval, renewal, endorsement, and cancellation flows with compliance/event logging.
5. **Injury Claim Registration:** Submission and tracking of claims, including incident/witness data, status workflows, and completeness checks.

**Workflow mapping aligns with stories and BRD business rules (see Appendix).**

---

## 3. Application Architecture & Component Breakdown

### Architecture Overview

- **Backend:** FastAPI (Python 3.11+)
- **Database:** SQLite (file-based, ACID-compliant)
- **Frontend:** SPA (HTML5/JS, AJAX, fetch API to FastAPI endpoints)

#### Component Breakdown
- Employer Onboarding API & Services
- Employee Classification Service/API
- Payroll / Premium Calculation Engine
- Policy Lifecycle Management Service/API
- Injury Claim Management Service/API
- Audit Logging Service
- Authentication & RBAC Module
- UI SPA: Registration, Classification, Premium Calc, Policy Admin, Claim Forms

### Architecture Diagram

Mermaid diagram provided below.

## 3.1 Architecture Diagram

```mermaid
flowchart TD
  subgraph backend["Backend (FastAPI, Python 3.11)"]
    onboarding_api["Employer Onboarding API"]
    classification_api["Employee Classification API"]
    premium_api["Premium Calculation Engine"]
    policy_api["Policy Lifecycle API"]
    claim_api["Injury Claim API"]
    auth["Authentication & RBAC"]
    audit["Audit Logging"]
    sqlite_db["SQLite Database"]
  end
  subgraph frontend["Frontend SPA (HTML/JS)"]
    reg_form["Registration Form"]
    classification_form["Classification Entry Form"]
    payroll_ui["Premium Calculation UI"]
    policy_ui["Policy Admin UI"]
    claim_ui["Claim Registration UI"]
    dashboard["Admin Dashboard"]
  end

  reg_form -- "POST /register" --> onboarding_api
  onboarding_api -- "store/query" --> sqlite_db
  classification_form -- "POST/GET /employees" --> classification_api
  classification_api -- "store/query" --> sqlite_db
  payroll_ui -- "POST/GET /premium" --> premium_api
  premium_api -- "read" --> classification_api
  premium_api -- "read" --> sqlite_db
  premium_api -- "audit" --> audit
  policy_ui -- "POST/GET /policy" --> policy_api
  policy_api -- "store/query" --> sqlite_db
  policy_api -- "audit" --> audit
  claim_ui -- "POST/GET /claim" --> claim_api
  claim_api -- "store/query" --> sqlite_db
  claim_api -- "audit" --> audit
  dashboard -- "GET /admin" --> backend
  backend -- "validate" --> auth
  backend -- "log" --> audit
```

## 5. API Design & Integration Points

### Backend API Endpoints (FastAPI)

- **POST /register**: Employer onboarding (fields validated, EIN uniqueness enforced)
- **POST /employees**: Add employee/classification data (valid NCCI codes, payroll, uniqueness)
- **GET /employees**: Retrieve employee/classification data
- **POST /premium**: Premium calculation (sum-product logic, audit triggers)
- **GET /premium**: Retrieve calculated premium
- **POST /policy**: Issue new policy (after underwriting approval)
- **PATCH /policy/{id}**: Policy renewal, endorsement, cancellation
- **GET /policy/{id}**: Get policy status/details
- **POST /claim**: Register workplace injury claim
- **GET /claim/{id}**: Get claim status/details
- **POST /login**: User authentication (password encryption)
- **GET /audit**: Retrieve audit logs (admin only)

### Integration & SPA Frontend
- SPA uses AJAX/fetch to call FastAPI endpoints
- Input validation enforced both client and server side
- Error messages surfaced in forms per business requirements
- OpenAPI documentation generated for all endpoints (auto-doc by FastAPI)

---

## 6. Security & Compliance

### Authentication & Authorization
- Passwords encrypted at rest (bcrypt or equivalent)
- Role-based access: employer/admin/claimant
- Authorization enforced on all critical endpoints (policy admin, audits, claims)
- Secure registration email confirmation

### Data Privacy & Regulatory Compliance
- Sensitive personal data encrypted in transit (HTTPS/TLS)
- Audit logs capture all changes to payroll, classification, policy, and claim records (user, timestamp, before/after value)
- EINs and claim data validated per US regulatory requirements
- Compliance checks for policy cancellation, issuance, and claim registration

### Error Handling
- Duplicate EIN/account: rejected with notification
- Invalid classification codes: rejected & user prompted
- Missing/invalid payroll: blocked & prompt for correction
- Policy cancellation without notice: blocked/compliance alert
- Incomplete claim: blocked/fields highlighted

---

## 9. Module Dependencies

### Dependency Table
| Module                  | Depends On                | Description                                |
|-------------------------|--------------------------|--------------------------------------------|
| Employer Onboarding     | Auth, SQLite, AuditLog   | Needs secure reg, persists account data     |
| Employee Classification | Employer, SQLite, AuditLog, RateTable | Requires onboarding and rate table for validation|
| Premium Calculation     | EmployeeClassification, RateTable, AuditLog | For sum-product calculation and audits      |
| Policy Lifecycle        | Employer, PremiumCalculation, AuditLog | Policy issuance depends on employer/premium |
| Claim Registration      | Policy, Employer, AuditLog| Claims tied to policies and audit events     |
| Audit Logging           | All modules               | Records critical changes                    |
| Authentication/RBAC     | User, modules             | Controls access to all modules              |


### Validated Mermaid Dependency Diagram

```mermaid
flowchart TD
  employer_onboarding["Employer Onboarding"] --> authentication["Authentication"]
  employer_onboarding --> sqlite["SQLite DB"]
  employer_onboarding --> audit["Audit Logging"]

  employee_classification["Employee Classification"] --> employer_onboarding
  employee_classification --> sqlite
  employee_classification --> audit
  employee_classification --> rate_table["Rate Table"]

  premium_calculation["Premium Calculation"] --> employee_classification
  premium_calculation --> rate_table
  premium_calculation --> audit

  policy_lifecycle["Policy Lifecycle"] --> employer_onboarding
  policy_lifecycle --> premium_calculation
  policy_lifecycle --> audit

  claim_registration["Claim Registration"] --> policy_lifecycle
  claim_registration --> employer_onboarding
  claim_registration --> audit

  authentication --> user["User"]
  audit --> all_modules["All Modules"]
```

## 10. Architecture Decision Records (ADRs)

### ADR-001: Application Language & Framework
- **Status:** Accepted
- **Date:** 2026-12-30
- **Context:** The project requires regulatory compliance, rapid development, and a modern Python ecosystem.
- **Decision:** Use Python 3.11+ and FastAPI for all backend services.
- **Options Considered:** Flask, Django, Node.js, Java Spring Boot. FastAPI offers async, auto-doc, and modern Python support.
- **Consequences:** FastAPI supports OpenAPI and scalable API-first development.

### ADR-002: SQLite for Persistent Storage
- **Status:** Accepted
- **Date:** 2026-12-30
- **Context:** Moderate scale requirements, minimal ops overhead.
- **Decision:** Use SQLite as the primary database for persistence.
- **Options Considered:** PostgreSQL, MySQL, MongoDB. SQLite is file-based, easy to integrate/deploy for 1-8GB scale.
- **Consequences:** Simple backups, low ops, migration plan for >8GB or >100k records.

### ADR-003: SPA Frontend (HTML5/JavaScript)
- **Status:** Accepted
- **Date:** 2026-12-30
- **Context:** Must provide responsive forms and dashboards for web users.
- **Decision:** Single-page HTML5/JavaScript app calls FastAPI endpoints.
- **Options Considered:** React, Angular, Vue. HTML5 SPA is simpler for rapid delivery and avoids dependency bloat.
- **Consequences:** Lightweight UI; migration to React if needed for future modules.

### ADR-004: Regulatory Compliance & EIN Validation
- **Status:** Accepted
- **Date:** 2026-12-30
- **Context:** Regulatory requirement for valid/unique EINs for employer accounts.
- **Decision:** EIN validation logic (format, uniqueness) enforced in registration backend. Compliance checks coded per BRD.
- **Options Considered:** External EIN check APIs, custom regex/lookup. Custom logic with server-side checks.
- **Consequences:** Ensures legitimacy, blocks invalid/duplicate registration.

### ADR-005: Audit Logging Infrastructure
- **Status:** Accepted
- **Date:** 2026-12-30
- **Context:** BRD mandates audit logging for key field changes.
- **Decision:** Central AuditLog table, middleware triggers for all critical operations (payroll, policy, claims).
- **Options Considered:** Custom log files, external SIEM, DB-based logs. DB-based logs preferred for integrated audits.
- **Consequences:** All changes traceable; admin dashboard provides access.

---

## 11. Non-Functional Requirements Mapping & Trade-offs

### Performance
- Target: API response, page load <2s (p99)
- Trade-off: SQLite for moderate performance, scale-out when required (migration plan)

### Security
- Passwords encrypted at rest (bcrypt/argon2)
- HTTPS/TLS mandatory for all API/SPA traffic
- Role-based access enforced
- Audit logs ensure traceability

### Availability
- 99% uptime during business hours
- Single-node SQLite limits HA, can migrate to Postgres for multi-node/HA if future demand

### Usability
- SPA fully responsive, HTML5 standards
- Error messages match business rules; UI forms mapped to backend validations

### Auditability
- Change logs for all critical fields; audit log table with before/after values, user and timestamp

### Trade-offs
- SQLite chosen for simplicity but cap at 8GB/100k records — migration plan in place
- SPA via HTML/JS (no framework) reduces code complexity but may limit power user features
- FastAPI selected for async, OpenAPI and speed, not as mature as Flask/Django for some legacy use

---

## 12. Appendix

### Glossary
- **EIN:** Employer Identification Number
- **NCCI:** National Council on Compensation Insurance (job class codes)
- **SPA:** Single-Page Application
- **RBAC:** Role-Based Access Control

### Open Questions (aligned with BRD)
- Which rate table/class code standard to use for initial deployment? (NCCI, SIC/NAICS, custom?)
- Minimum coverage/premium thresholds by state/employer size?
- State-specific compliance workflows in scope?
- Claims data privacy level (HIPAA/state-specific)?
- Preferred authentication method (SSO, MFA)?
- Real-time integration with reporting/audit systems?

### References
- BA-dynamic-agent/BRD.md
- PO-dynamic-agent/USER_STORIES.md
- User request
- Industry standards (NCCI, US workers’ comp regulations)
