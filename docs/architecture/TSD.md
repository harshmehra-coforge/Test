# Technical System Design (TSD)
**Project:** Cyber Liability Insurance Web Application
**Platform:** Python 3.11+, FastAPI, SQLite, SPA HTML/JavaScript (no authentication, no integrations)

---

## 1. System Overview
This system delivers an end-to-end Cyber Liability Insurance web application targeting small business users. The solution is entirely self-contained:
- Backend: Python 3.11+ with FastAPI, business logic, and SQLite for persistent storage
- Frontend: Single-page HTML/JavaScript web application, minimalistic for clarity
- No user authentication or external APIs (session is anonymous)
- No out-of-scope integrations (payments, third-party underwriters, mobile app)

## 2. Architecture Goals
- Fully digital, rapid insurance quoting and policy issuance
- Minimal operational friction (no logins, instant quoting)
- Stateless, scalable web application with local persistence
- Compliance with basic US cyber insurance template standards
- Accessible (WCAG 2.1 AA), mobile-optimized UI
- Strict data privacy (no external exposure)

## 3. Key Use Cases
- Application intake and business info collection (anonymous session)
- Cyber hygiene/risk questionnaire
- Instant quoting, eligibility assessment and decline flows
- Policy option selection and explanation of coverages/exclusions
- Policy generation and download (PDF or HTML)
- Responsive SPA navigation (no full page reloads)

## 4. Functional Scope Summary
- RESTful API for SPA UI (FastAPI)
- SQLite business, quote, policy data persistence
- Configurable coverage/deductible options (from rate tables)
- Business rules: eligibility, exclusions, validation
- Document generation: policy output (PDF/HTML), downloadable to user

## 5. System Architecture

### 5.1 Component Overview
- **Backend (FastAPI/Python 3.11+)**: Exposes REST APIs for SPA, implements all business logic, policy quoting, and document generation. 
- **Database (SQLite)**: Stores applications, quotes, issued policies. All data remains local. 
- **Frontend (SPA: HTML/JavaScript)**: Single-page app, collects info, displays quotes/options, handles policy issuance/download. 
- **Session Model**: Stateless/anonymous; session managed client-side (local storage for draft state, server for final records).

### 5.2 Architecture Diagram

#### Rendered as Mermaid 10:

```mermaid
flowchart TB
  subgraph browser["Client Browser (SPA)"]
    ui["SPA HTML/JavaScript UI"]
  end
  subgraph api["FastAPI Backend"]
    app_api["/api/application (POST/GET)"]
    quote_api["/api/quote (POST)"]
    policy_api["/api/policy (POST/GET)"]
    doc_api["/api/policy_doc (GET)"]
  end
  db[("SQLite DB: Application, Quote, Policy tables")]

  ui -- "AJAX/Fetch" --> app_api
  ui -- "AJAX/Fetch" --> quote_api
  ui -- "AJAX/Fetch" --> policy_api
  ui -- "Download" --> doc_api

  app_api -- "Read/Write" --> db
  quote_api -- "Read/Write" --> db
  policy_api -- "Read/Write" --> db
  doc_api -- "Read" --> db
```

### 5.3 Request Flow
1. User fills application form in SPA (JavaScript)
2. Client submits data to FastAPI (`/api/application`)
3. FastAPI validates and persists to SQLite
4. Quote calculation via `/api/quote` (server applies business rules, uses rate table)
5. Client receives quote, sees coverage/exclusions/options
6. User selects terms, submits to `/api/policy` for issuance
7. Policy generated and saved; download link from `/api/policy_doc`

## 6. API Design, Data Models & Workflow

### 6.1 REST API Endpoints
| Path                   | Method | Purpose                                   |
|------------------------|--------|-------------------------------------------|
| /api/application       | POST   | Submit application data                   |
| /api/application       | GET    | Retrieve submitted application (by id)    |
| /api/quote             | POST   | Get quote for submitted application       |
| /api/policy            | POST   | Issue policy (after quote acceptance)     |
| /api/policy            | GET    | Get issued policy by id                   |
| /api/policy_doc        | GET    | Download generated policy document        |

### 6.2 Data Models
- **Application:**
  - `id` (int, PK)
  - `business_name` (str)
  - `address` (str)
  - `industry` (str)
  - `annual_revenue` (int)
  - `employee_count` (int)
  - `risk_responses` (JSON: list of Q/A)
  - `created_at` (timestamp)
- **Quote:**
  - `id` (int, PK)
  - `application_id` (FK)
  - `premium` (float)
  - `coverage_options` (JSON)
  - `deductible_options` (JSON)
  - `eligibility` (bool)
  - `exclusions` (JSON)
  - `generated_at` (timestamp)
- **Policy:**
  - `id` (int, PK)
  - `application_id` (FK)
  - `selected_coverage` (float)
  - `selected_deductible` (float)
  - `premium` (float)
  - `exclusions` (JSON)
  - `issued_at` (timestamp)
  - `policy_doc_path` (str or file ref)

### 6.3 Core Workflow
- **Application Submission → Quoting → Policy Issuance → Download**
- Input validation at each REST endpoint
- Stateless workflow: each session can be fully anonymous, data is referenced by generated ids (session key in SPA local storage until policy issued)
- Rate table: In-code mapping of business size/industry and risk factor to premium/eligibility
- No persistent sessions; CSRF handled by basic API protections (no login required)

## 7. Non-Functional Requirements (NFRs)
| NFR ID     | Description                                                     | Value                   | Rationale                                          |
|------------|-----------------------------------------------------------------|-------------------------|---------------------------------------------------|
| NFR-1      | End-to-end completion time (policy issuance)                    | ≤ 10 seconds            | User experience, rapid flow (BR-CLI.7.2)           |
| NFR-2      | SPA app concurrency (simultaneous browser sessions)             | 500 concurrent users    | Expected small biz pilot load; SQLite safe limit    |
| NFR-3      | Data privacy                                                    | 100% local storage      | No external exposure (BR-CLI.7.4)                  |
| NFR-4      | Accessibility                                                   | WCAG 2.1 AA             | Required for compliance (BR-CLI.7.3)               |
| NFR-5      | Data durability                                                 | 99.99% (local backup)   | Policy records not lost to casual server faults     |
| NFR-6      | Regulatory compliance                                           | US template standards   | Policy text, exclusions justified                  |
| NFR-7      | UI mobile responsiveness                                        | Mobile-first            | Users on phones/tablets                            |
| NFR-8      | API average latency (p95)                                       | <150ms per request      | For responsive SPA navigation                      |

**Rationale:** All values chosen to maximize rapid quoting, privacy, compliance, and robust user experience within a simple, stateless SPA architecture.

## 8. Observability

### 8.1 Signals Table
| Signal               | Source                  | Metric Type | SLI/SLO                      | Alert Trigger                      |
|----------------------|-------------------------|------------|------------------------------|-------------------------------------|
| App form submits     | API logs                | Counter    | Submit count, error % <2%    | Error rate >2%                     |
| Quote calc latency   | API response (quote)    | Timer      | p95 <150ms                   | p95 >300ms                         |
| Policy issuance time | End-to-end UX timer     | Timer      | ≤10 sec end-to-end           | Any >15 sec                        |
| Policy doc download  | API logs                | Counter    | Download count, error % <1%  | Error rate >1%                     |
| Frontend JS errors   | Browser console log     | Counter    | <1% error events             | Any burst >3/min                   |

### 8.2 Dashboards & Alerts
- Basic API metrics dashboard (latency, submits, errors per endpoint)
- User journey funnel (submit → quote → issue → download) completion rates
- Simple email/console alerts for error SLO breaches (via FastAPI logging hooks)

### 8.3 Observability Rationale
Maximally lightweight. All signals captured via API logs and minimal frontend instrumentation (console error). No external SIEM/export.

## 9. Scalability & Capacity Planning

### 9.1 Scaling Table
| Component    | Scale Model     | Max Capacity               | Scaling Triggers/Thresholds          |
|--------------|-----------------|----------------------------|--------------------------------------|
| FastAPI API  | Process scale   | ~200 RPS (w/ Gunicorn/Uvicorn, single server) | CPU >70%, p95 latency >200ms         |
| SQLite DB    | File-based      | ~25k complete policies, ~100k applications    | DB file size >4GB, IO latency >100ms |
| SPA Frontend | Static hosting  | 5,000 simultaneous browsers                    | Static file server capacity           |

**Rationale:** SQLite is chosen for simplicity; warning at upper data/IO limits. Stateless API layer means vertical scaling is trivial for MVP.

### 9.2 Capacity Estimate
- Launch expectation: 25-50 concurrent users (test/pilot)
- 1k policies issued in first 3 months (pilot grant/sponsor target)
- DB: ~500KB per 1,000 policies/applications; daily backup recommended.

## 10. Module Dependencies

### 10.1 Dependency Table
| Module          | Depends On             | Type               |
|-----------------|------------------------|--------------------|
| SPA Frontend    | FastAPI API            | REST (AJAX)        |
| FastAPI API     | SQLite DB              | DB driver (sync)   |
| Policy Generator| FastAPI, DB            | Internal import    |
| Rate Table      | FastAPI                | In-code config     |
| DB Schema       | SQLite                 | DDL statements     |

### 10.2 Dependency Graph

```mermaid
flowchart TD
  spa["SPA Frontend (HTML/JS)"] --> api["FastAPI API"]
  api --> db["SQLite DB"]
  api --> gen["Policy Generator"]
  gen --> db
  api --> rt["Rate Table (in-code)"]
  db -.-> schema["DB Schema"]
```

## 11. Architecture Decision Records (ADR)

### ADR-001: Database Choice
- **Status:** Accepted (2026-12-28)
- **Context:** No authentication, no integration, lightweight deployment, MVP
- **Decision:** Use SQLite (file-based) for all storage
- **Options Considered:** PostgreSQL (rejected: overkill), TinyDB (no schema), in-memory (no persistence)
- **Consequences:** Easy deploy/dev, up to ~100k records practical. For scale, can migrate to Postgres later; migrations simple.

### ADR-002: API Architecture
- **Status:** Accepted (2026-12-28)
- **Context:** REST/JSON endpoints for a single-page app; no user sessions needed
- **Decision:** RESTful FastAPI API (stateless) with clear resource boundaries
- **Options:** GraphQL (unneeded), mixed API/proxy (unneeded)
- **Consequences:** Clean SPA separation, easy for dev tools or tests

### ADR-003: Frontend Delivery
- **Status:** Accepted (2026-12-28)
- **Context:** SPA simplicity, direct user focus (small business owners, no login needed)
- **Decision:** Simple modern HTML/JS SPA, mobile-friendly
- **Options:** React (overkill), multi-page web (excess reloads), server-side rendering (unneeded)
- **Consequences:** Fast load, low JS complexity, can adapt later to React/Vue if advanced features needed

### ADR-004: Document Generation
- **Status:** Accepted (2026-12-28)
- **Context:** Policy docs must be downloadable, plain/explainable
- **Decision:** Generate HTML for in-browser view/download; PDF support via server-side conversion (libre or wkhtmltopdf)
- **Options:** Only PDF (harder preview), only HTML (some compliance risk)
- **Consequences:** Users can preview and download. Compliance needs may drive PDF default in future.

### ADR-005: Business Rules Enforcement
- **Status:** Accepted (2026-12-28)
- **Context:** Must reject ineligible applications (excluded industries, recent incidents)
- **Decision:** Rule-driven eligibility check before quote/policy
- **Options:** Free-form, allow all, later manual review
- **Consequences:** Consistent, fast, but may limit some edge-case users
