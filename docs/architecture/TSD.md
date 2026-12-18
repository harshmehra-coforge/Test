# Technical Specification Document (TSD)
## Marine Cargo Insurance Management Web Application
**Date:** 2026-12-18  
**Version:** 1.0  
**Status:** Production Draft

---

## 1. Document Approach

### Project Profile
- **Archetype:** Transactional web application, regulated insurance domain
- **Interaction Style:** Sync REST (FastAPI), JSON, JWT authentication, SPA frontend
- **Functional Scope:** Policy lifecycle, claims, underwriting, reporting, payment integration, document generation
- **Data Profile:** Relational, moderate volumes, 7-year retention, PII & payment info, audit logs
- **Integrations:** Payment processor (REST), document export/download
- **Compliance/Security:** Regulatory retention, RBAC, audit logging, field encryption

### Mode
- **DEEP:** >10 components, regulated, multi-role, payment integration, compliance requirements

### Technology Stack
- **Source:** Direct user request and BRD
- Python 3.11+, FastAPI, SQLite, HTML/JavaScript SPA frontend
- JWT-based authentication, file-based SQLite persistence, single-page reporting

### Tailoring Table
| Topic                         | Included / Omitted | Reason (signal)                 |
|-------------------------------|--------------------|---------------------------------|
| Event & messaging design      | Omitted            | No async broker or messaging FR |
| Batch/scheduled jobs          | Omitted            | No batch FR in scope            |
| Payment integration           | Included           | FR-1.7.1, regulated payments    |
| Policy lifecycle & state      | Included           | FR-1.1.x, regulated retention   |
| Document generation/export    | Included           | FR-1.5.1, policy/claim export   |
| Reporting                     | Included           | FR-1.6.x, regulatory/ops flows  |
| API contracts & security      | Included           | REST FRs, RBAC, audit reqs      |
| Observability, scalability    | Included           | NFR-1.x, anchors 10-11          |

### FR/NFR Traceability Table
| Requirement | Summary                                   | Addressed in     | Design Element                        |
|-------------|-------------------------------------------|------------------|----------------------------------------|
| FR-1.1.1    | Quote marine insurance, cargo/voyage info | §4, §5.2         | API / Policy Service                   |
| FR-1.1.2    | Underwriting/issue policies                | §5, §7           | Underwriting/Policy Service            |
| FR-1.1.3    | Amend/renew/cancel policies                | §5.3, §6.1       | Policy lifecycle, API endpoints        |
| FR-1.2.1    | Submit claims w/ docs                      | §4, §5.4         | Claims Service/API                     |
| FR-1.3.1    | Risk evaluation                            | §5.5             | Underwriting module, role matrix       |
| FR-1.4.1    | Role onboarding & RBAC                     | §8, §9           | Auth subsystem, permissions            |
| FR-1.5.1    | Generate documents for download            | §5.6, §7         | Docs Service, HTML/PDF export          |
| FR-1.6.1    | Reporting for compliance/ops               | §7, §11          | Reporting Service, export endpoints    |
| FR-1.7.1    | Payment processor integration              | §6.2, §8         | Payment API, integration contract      |
| NFR-1.2     | 99.5% uptime (biz hours)                   | §10, §11         | Deployment, scaling, SLOs              |
| NFR-1.3     | Actions <2s latency                        | §10, §12         | Performance targets, monitoring, tests |
| NFR-1.4     | Secure storage, daily backup               | §9, §10          | Encryption, backup routine             |
| NFR-1.5     | Regulatory audit/retention/privacy         | §5, §9, §10      | DB schema, logs, role controls         |
| NFR-1.6     | Usability: no training required            | §2, §5.1         | UI simplicity, SPA design              |

---

## 3. Architecture & Components Overview

### 3.1 Component Architecture Diagram
```mermaid
flowchart TD
    subgraph frontend["HTML/JS SPA Frontend"]
        ui["Policy, Claims, Reporting UI"]
    end
    subgraph api["Python FastAPI Backend"]
        auth["Authentication & RBAC"]
        policy["Policy Service"]
        claims["Claims Service"]
        underwriting["Underwriting Service"]
        reporting["Reporting Service"]
        docs["Document Generation Service"]
        payments["Payment Integration Service"]
    end
    subgraph db["SQLite Database"]
        sqldb["Policy & Claims Data"]
    end
    ui -->|"REST, JWT"| auth
    ui -->|"REST, JWT"| policy
    ui -->|"REST, JWT"| claims
    ui -->|"REST, JWT"| underwriting
    ui -->|"REST, JWT"| reporting
    ui -->|"REST, JWT"| docs
    ui -->|"REST, JWT"| payments
    auth --> sqldb
    policy --> sqldb
    claims --> sqldb
    underwriting --> sqldb
    reporting --> sqldb
    docs --> sqldb
    payments --> sqldb
```

### 3.2 Components Table
| Component | Responsibility | Internal Dependencies | External Dependencies |
|-----------|---------------|----------------------|----------------------|
| SPA UI    | Policy/Claims/Reporting workflow | FastAPI API           | None                   |
| FastAPI Auth | JWT/RBAC, session mgmt      | SQLite DB              | None                   |
| Policy Service | Manage quote, bind, amend, renew, cancel | Auth, SQLite DB | None |
| Claims Service | Claims submission/review/settlement | Auth, Policy, SQLite DB | None |
| Underwriting  | Risk assessment, approval    | Policy, SQLite DB      | None                   |
| Reporting     | Regulatory/report export     | Policy, Claims, SQLite DB | None               |
| Docs Service  | Policy/claim document generation | Policy, Claims, SQLite DB | None |
| Payments      | Premium collection, webhook  | Policy, Auth, SQLite DB | Payment processor REST |
| SQLite DB     | Data persistence, retention  | N/A                    | None                   |

---

## 5. Domain Business Rules & State Lifecycles
### 5.1 Key Business Rules (decision table)
| Rule ID | Description | Condition | Action | Enforcement |
|---------|-------------|-----------|--------|-------------|
| BR-1.1  | Only valid marine cargo types eligible | Cargo type in predefined list | Allow quote | API validation |
| BR-1.2  | Policies specify cargo, voyage, etc.   | All fields entered            | Allow bind  | API validation |
| BR-1.3  | Claims only w/in coverage period        | Date within policy period     | Accept claim| API validation |
| BR-1.4  | Premium paid before policy issuance     | Payment status == PAID        | Issue policy| Payments Service |
| BR-1.5  | Policy/claims archived 7 years         | All docs/records archival     | Store       | DB backup, retention |
| BR-1.6  | User access by role                    | Role == permitted             | Allow action| RBAC, Auth Service |
| BR-1.7  | Underwriting approval (threshold)      | Value > threshold             | Require approval| Underwriting Service |

### 5.2 Policy Lifecycle (state diagram)
```mermaid
stateDiagram-v2
    [*] --> Quotation
    Quotation --> Underwriting
    Underwriting --> Approval
    Approval --> Payment
    Payment --> Issuance
    Issuance --> Active
    Active --> Amendment
    Amendment --> Renewal
    Renewal --> Cancellation
    Cancellation --> Archived
    Archived --> [*]
```

### 5.3 Claim Lifecycle (state diagram)
```mermaid
stateDiagram-v2
    [*] --> Filed
    Filed --> Review
    Review --> Investigation
    Investigation --> Decision
    Decision --> Settlement
    Settlement --> Archived
    Archived --> [*]
```
---

## 7. API Contracts
### 7.1 REST Endpoint Summary
| Method | Path                | Auth | Request                | Response                     | Errors                 |
|--------|---------------------|------|------------------------|------------------------------|------------------------|
| POST   | /api/quote          | JWT  | Cargo, voyage, value   | Quote details, status        | 400, 403, 500          |
| POST   | /api/policy         | JWT  | Quote id, details      | Policy, certificate          | 400, 403, 500          |
| GET    | /api/policy/{id}    | JWT  | Policy id              | Policy details               | 401, 404, 500          |
| PUT    | /api/policy/{id}    | JWT  | Amendment, renewal     | Updated policy               | 400, 403, 500          |
| POST   | /api/claim          | JWT  | Policy id, docs, desc  | Claim ref, status            | 400, 403, 500          |
| GET    | /api/claim/{id}     | JWT  | Claim id               | Claim details                | 401, 404, 500          |
| POST   | /api/payment        | JWT  | Policy id, amount      | Payment status               | 400, 403, 500          |
| GET    | /api/report         | JWT  | Criteria               | Report/download link         | 401, 400, 500          |
| GET    | /api/doc/{id}       | JWT  | Document id            | Download document            | 401, 404, 500          |

### 7.2 OpenAPI Reference
All endpoints follow OpenAPI 3.1, JSON request/response schema, JWT bearer auth for all protected routes, CORS enabled for SPA interaction.

### 7.3 Error Handling
- Standardized error codes, descriptive messages, audit logs for denied/failed actions

---

## 10. Deployment, Scalability & Capacity
### 10.1 Deployment Overview
- FastAPI backend deployed as Python 3.11 service
- SPA frontend static hosting (Nginx or similar), served over HTTPS
- SQLite file-based DB stored securely on backend host with daily backup

### 10.2 Scaling Table
| Component         | Dimension       | Strategy        | Trigger/Limits      | Bottleneck & Mitigation        |
|-------------------|----------------|-----------------|---------------------|-------------------------------|
| SPA UI            | Concurrent users| Horizontal/Nginx| Host CPU >70%       | CDN for static assets          |
| FastAPI API       | API calls/sec   | Horizontal      | Threadpool, Host CPU| Add instance, thread tuning    |
| SQLite DB         | Data volume     | Vertical        | DB size <2GB/file   | Migrate to scalable DB (Postgres)|
| Payments Service  | Transactions    | Horizontal      | API timeout 2s      | Retry, alert, async fallback   |

### 10.3 Capacity Estimates
- SPA UI: 250 concurrent users, scalable via static hosting
- API: Up to 50 TPS main workflows; scaling via multi-process/thread
- SQLite: Target <500K records; migrate if DB size >2GB

---

## 11. Module Dependencies
### 11.1 Dependency Table
| Module          | Responsibility                    | Depends on            | External Dependencies    | Type         | Failure Impact & Fallback          |
|-----------------|-----------------------------------|-----------------------|--------------------------|-------------|------------------------------------|
| SPA UI          | User workflows, download, search  | FastAPI API           | None                     | REST         | Degraded UX; error display         |
| Auth Service    | JWT, RBAC                        | SQLite DB             | None                     | Data/REST    | Deny action; error message         |
| Policy Service  | Policy lifecycle                  | Auth, SQLite DB       | None                     | Data/REST    | Policy frozen; admin notification  |
| Claims Service  | Claims mgt                        | Policy, Auth, SQLite DB| None                    | Data/REST    | Claim processing paused            |
| Underwriting    | Risk evaluation                   | Policy, Auth, SQLite DB| None                    | Data/REST    | Block policy; alert                |
| Reporting       | Reports/export                    | Policy, Claims, SQLite DB| None                   | Data/REST    | Report delay; fallback logging     |
| Docs Service    | Document export/generation        | Policy, Claims, SQLite DB| None                  | Data/REST    | Export failure; requeue task       |
| Payments        | Premium/payment                   | Policy, Auth, SQLite DB| Payment REST            | REST         | Policy cannot issue; manual review |
| SQLite DB       | Persistent storage                | N/A                   | None                     | Data         | Data loss; restore from backup     |

### 11.2 Mermaid Dependency Graph
```mermaid
flowchart LR
    subgraph api["API Layer"]
        auth["Auth Service"]
        policy["Policy Service"]
        claims["Claims Service"]
        underwriting["Underwriting"]
        reporting["Reporting"]
        docs["Docs Service"]
        payments["Payments"]
    end
    subgraph infra["Infrastructure"]
        sqldb["SQLite DB"]
        payext(("Payment Processor REST"))
    end
    spa["SPA UI"]
    spa -->|"REST"| auth
    spa -->|"REST"| policy
    spa -->|"REST"| claims
    spa -->|"REST"| underwriting
    spa -->|"REST"| reporting
    spa -->|"REST"| docs
    spa -->|"REST"| payments
    auth -->|"Data"| sqldb
    policy -->|"Data"| sqldb
    claims -->|"Data"| sqldb
    underwriting -->|"Data"| sqldb
    reporting -->|"Data"| sqldb
    docs -->|"Data"| sqldb
    payments -->|"Data"| sqldb
    payments -->|"REST"| payext
```

## 12. Observability
### 12.1 Signals Table
| Signal     | What is measured                    | Tool        | SLI/SLO/threshold          | Alert & Action                |
|------------|-------------------------------------|-------------|----------------------------|-------------------------------|
| Latency    | Quotation, claim, payment workflows | Custom API log | <2s per action (NFR-1.3) | Email/slack to admin if >2s   |
| Errors     | API status codes, payment failures  | Log/Audit      | <1% error rate (NFR-1.2)  | Alert + incident report       |
| Traffic    | API requests per sec                | Log/metric    | 50 TPS sustained           | Alert if >50 TPS              |
| Saturation | Host CPU/memory                     | OS stats/log | CPU >70%                   | Scale/restart instance        |
| Data Size  | SQLite DB file size                 | File check   | <2GB                       | Alert if >2GB; migration plan |
| Audit      | Key events (policy, claim, payment) | Log/Audit    | 100% audit coverage        | Daily report                  |

### 12.2 SLIs/SLOs
- End-to-end action < 2s (p95)
- >99.5% uptime (business hours)
- 100% audit log coverage
- <1% workflow error rate

### 12.3 Dashboards
- Custom admin dashboard: workflow status, error rates, DB size, audit log coverage

### 12.4 Alerts
- Email/Slack to admin for workflow failures, DB thresholds, audit log anomalies

---

## 13. Risks, Assumptions, Delivery Roadmap, Open Questions
### 13.1 Risks Table
| Risk                | Impact      | Likelihood | Mitigation                  |
|---------------------|------------|------------|-----------------------------|
| DB file growth      | Data loss  | Medium     | Alert, migrate to Postgres  |
| Payment processor   | Policy delay| Medium    | Fallback/manual review      |
| Regulatory changes  | Non-compliance| Medium  | Monitoring, ADR update      |
| User credential leak| Reputation  | Low        | PBKDF2 hash, no raw storage |
| Single backend host | Downtime    | Medium     | Regular backup, HA upgrades |

### 13.2 Assumptions
- A-01: Eligible cargo types will be maintained as config (users/admins update as needed)
- A-02: Policy "complex/high-value" threshold set to $100,000 unless clarified
- A-03: Payment processor uses REST, signed JWT; provider selection pending
- A-04: Regulatory reporting fields/formats follow standard marine insurance templates unless provided
- A-05: SPA UI hosted as static site; not mobile-native
- A-06: Policy/claims/document backup performed daily via backend routine
- A-07: DB migration to scalable SQL possible if >2GB or >500K records
- A-08: All user credentials hashed, never stored raw

### 13.3 Delivery Roadmap
- Phase 1: Core workflows (quote, policy, claims, RBAC, reporting)
- Phase 2: Payment integration, document generation/export, audit logging
- Phase 3: Performance tuning, DB capacity review, backup automation, monitoring/alerts
- Phase 4: Compliance/regulatory enhancements, open question resolution

### 13.4 Open Questions
- What cargo codes/types, regulatory reporting fields/formats?
- What payment processor/provider (REST, JWT assumed)?
- Specific compliance standards for marine cargo insurance?
---

## 14. Architecture Decision Records
### ADR-001: FastAPI & Python 3.11 for Backend
- **Status:** Accepted
- **Date:** 2026-12-18
- **Context:** FR-1.1.x, NFR-1.1: Modern web, async API, compatible with SPA
- **Decision:** FastAPI 3.11+ backend
- **Options considered:** Flask (sync, less async); Django (overhead); FastAPI (async, efficient)
- **Consequences:** Efficient async API, wide Python ecosystem
- **Related:** §1, §3

### ADR-002: SQLite as the Initial Database
- **Status:** Accepted
- **Date:** 2026-12-18
- **Context:** NFR-1.1, NFR-1.4: Local, portable, moderate volume
- **Decision:** Embedded SQLite for all persistent data
- **Options considered:** SQLite (simple, local, quick); Postgres (scalable, ops overhead)
- **Consequences:** Fast prototype, simple deployment; migration to Postgres if outgrown
- **Related:** §3, §6, §10

### ADR-003: JWT/RBAC Authentication & Authorization
- **Status:** Accepted
- **Date:** 2026-12-18
- **Context:** FR-1.4.x, NFR-1.5: Multi-role, secure
- **Decision:** JWT bearer auth for SPA, role matrix for RBAC
- **Options considered:** Session cookies (limited SPA support), JWT (stateless, SPA/REST best)
- **Consequences:** Role-based access, scalable, audit-friendly
- **Related:** §7, §9

### ADR-004: SPA HTML/JS Frontend
- **Status:** Accepted
- **Date:** 2026-12-18
- **Context:** FR-1.1.x, NFR-1.6: Responsive, user accessible
- **Decision:** HTML/JS SPA, static site for all workflows
- **Options considered:** React/Vue (heavier, but more modular); Vanilla JS SPA (lightweight, quick iteration)
- **Consequences:** Fast user workflows, flexible UI
- **Related:** §3, §5

### ADR-005: Document Auto-Generation
- **Status:** Accepted
- **Date:** 2026-12-18
- **Context:** FR-1.5.x: Downloadable policy/certificate/claim docs
- **Decision:** Dynamic HTML/PDF per entity
- **Options considered:** Manual document upload (error-prone), auto-generation (accurate, audit)
- **Consequences:** Meets compliance, speeds workflows
- **Related:** §5, §8

### ADR-006: Daily Backup Routine
- **Status:** Accepted
- **Date:** 2026-12-18
- **Context:** NFR-1.4, NFR-1.5: Audit, retention, compliance
- **Decision:** Scheduled daily backup of DB and docs
- **Options considered:** No backup (risky); daily backup (regulatory minimum)
- **Consequences:** Data integrity, meets regulation
- **Related:** §6, §10

### ADR-007: REST Payment Integration
- **Status:** Accepted
- **Date:** 2026-12-18
- **Context:** FR-1.7.1: Outbound payments to external provider
- **Decision:** Use REST, signed JWT for payment interaction
- **Options considered:** Direct manual entry (error prone); REST API integration (automation, traceability)
- **Consequences:** Traceable payments, easy integration
- **Related:** §7, §8

### ADR-008: Regulatory Retention & Audit
- **Status:** Accepted
- **Date:** 2026-12-18
- **Context:** NFR-1.5: 7-year record retention, audit logs
- **Decision:** Enforce RBAC, encrypted storage, full audit logging
- **Options considered:** Partial (non-compliant); full (compliant, auditable)
- **Consequences:** Meets regulatory retention, privacy requirements
- **Related:** §9, §10
---
