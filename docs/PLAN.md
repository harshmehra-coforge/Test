# PLAN.md — Deployment Engineering Plan for Property & Casualty Insurance Web Application

## 1. Context and Scope

**Purpose:**
Develop a Property & Casualty (P&C) Insurance web application enabling Quote creation, Policy Administration, and FNOL Claims management end-to-end, implementing all specified compliance business rules. The system provides a single-page HTML/JS frontend, FastAPI Python backend, and SQLite data persistence; no authentication or external dependencies. Full traceability is maintained from requirements through implementation, test, and deploy.

**In-scope:**
- Quote creation, policy issuance/administration, coverage validation, FNOL claim submission as per TSD
- Strict business rule enforcement at API and DB level
- Audit log for all transactions
- SPA frontend; full coverage of endpoints, validation, and test cases
- Local deployment; Dockerfile and runbook

**Out-of-scope:**
- Authentication, external integrations, advanced features (deductibles, fraud detection, underwriting, per TSD assumption)

**Assumptions:**
- Adheres to business rules from BRD (v1) and TSD (2026-12-16)
- Data model follows SQLite DDL in TSD
- No optional or external integrations

## 2. Stack and Rationale

- **Language**: Python 3.11+ (TSD, NFR-1)
- **Framework**: FastAPI for async REST API (TSD, ADR-001)
- **Datastore**: SQLite (in-process, single file; TSD, ADR-004)
- **Frontend**: HTML/JS SPA (TSD, A-01)
- **Container**: Docker (deployment, TSD, NFR-1)
- **Testing**: pytest (default: TSD silent)
- **CI**: stub with lint/test/build (default: TSD silent)

## 3. Architecture and Layering

- Layered design: api → service → repository → model → DB
- All services validated with business rules at API and DB layer
- SPA interacts via REST endpoints; no authentication
- Audit log for all actions

### Architecture Diagram

```mermaid
flowchart TD
  subgraph spa["Frontend (HTML/JS SPA)"]
    ui["User Interface"]
  end
  ui --> apigw["FastAPI Gateway"]
  apigw --> quote["Quote Service"]
  apigw --> policy["Policy Service"]
  apigw --> claim["Claim (FNOL) Service"]
  quote --> db["SQLite Database"]
  policy --> db
  claim --> db
  apigw -.-> audit["Audit Log"]
  db <--> audit
```

## 4. Module Breakdown

- **app/main.py:** Entrypoint, FastAPI instance, startup/shutdown, router registration
- **app/core/config.py:** Reads and validates environment variables
- **app/core/logger.py:** Structured logging module
- **app/core/audit.py:** Audit log utilities (writes audit_log table)
- **app/models/**: Domain entities (Quote, Policy, Claim, Adjuster, AuditLog)
- **app/schemas/**: Pydantic schemas for API payloads & validations
- **app/repository/**: Data access layer, SQLite CRUD per entity
- **app/service/**: Business rule enforcement and domain logic (quote rating, policy issuance, coverage validation, claim registration)
- **app/api/routes/**: REST endpoint routers (quotes, policies, claims, health)
- **app/templates/index.html:** SPA entrypoint (HTML/JS webform)
- **migrations/README.md:** Migration/DDL policy and notes
- **tests/**: pytest test suite (test_app.py + domain tests)
- **Dockerfile:** Containerization, pinned image, healthcheck
- **.env.example:** Environment config stub
- **README.md:** Full project view
- **SCAFFOLD_INDEX.md:** Scaffold file/folder index (auto-generated)

## 5. Target Folder Structure

```text
app/                # FastAPI backend (core, models, services, repository, routers, schemas)
    main.py         # App entrypoint
    core/           # Config, logger, audit utilities
    models/         # Domain models (Quote, Policy, Claim, Adjuster, AuditLog)
    schemas/        # Pydantic schemas
    repository/     # Data access logic
    service/        # Business rules, use cases
    api/routes/     # API routers for each entity
    templates/      # SPA HTML (index.html)
migrations/         # Migration policy/readme
.tests/             # Automated test suite
    test_app.py     # Main test coverage
    conftest.py     # Fixtures
config/             # .env.example and settings module
Dockerfile          # Container spec
.dockerignore       # Docker ignore file
README.md           # Project view and usage
SCAFFOLD_INDEX.md   # Scaffold file index
```

## 6. Configuration and Secrets

- All config from environment; `.env.example` lists all variables:
    - `DATABASE_URL` (optional: defaults to local SQLite file)
    - `LOG_LEVEL` (optional: default `INFO`)
    - No real secrets used; all values are placeholders
- Real secrets (future): CI/CD secret store
- Config loaded and validated in core/config.py at startup
- No credentials needed (TSD assumption)

## 7. Data

- **Datastore:** SQLite (single-file, local)
- **Tables:** quotes, policies, claims, adjusters, audit_log
- **Schema:** as per TSD DDL
- **Indexes:** default per PK; extendable
- **Migration policy:** forward-only; DDL reviewed; run before rollout; documented in `migrations/README.md`
- **Backup/retention:** TSD silent
- **Entity model stubs:** In app/models/

## 8. API Surface

- **Endpoints:** (see TSD 6)
    - Quotes: POST/GET/PATCH `/quotes`
    - Policies: POST/GET/PATCH `/policies`
    - Claims: POST/GET/PATCH `/claims`
    - Health: GET `/health/live`, `/health/ready`
- **Schemas:** Per TSD, business rule match
- **Validation:** Pydantic + DB constraints
- **Errors:** 400 Bad Request for business rule violation
- **Idempotency:** Per endpoint
- **Pagination:** TSD silent; default: not implemented

## 9. Cross-cutting Concerns

- **Logging:** Structured logs per module; fields: timestamp, level, module, request id
- **Error handling:** Explicit error paths and actionable messages (API)
- **Shutdown:** FastAPI graceful termination, DB cleanup
- **Messaging:** None (TSD silent)

## 10. Testing Strategy

- **Tools:** pytest
- **Structure:** tests/ mirrors app/
- **Fixtures:** conftest.py
- **Coverage:** All business rules, model validation, API contract, audit paths
- **Test suite:** test_app.py — rating, policy validation, FNOL claim validation
- **Milestone: test suite passing in CI**
- **Coverage target:** Open question (TSD silent)

## 11. Build and Deployment

- **Dockerfile:** Pinned Python base image, non-root, healthcheck
- **.dockerignore:** Python/IDE/CI junk and secrets excluded
- **Runbook and README.md:** Local setup, run/test instructions
- **CI/CD:** Lint, test, build stages (stub provided)
- **Promote:** Manual (dev → staging → prod; default: TSD silent)
- **Rollback:** Manual (default: TSD silent)
- **Readiness/liveness:** Health endpoints

## 12. Security Checklist

- Input validation at API using Pydantic business rules
- DB operations use parameterised queries (repository/)
- No plaintext passwords or real secrets
- Dependency pinning in requirements.txt/pyproject.toml
- No tokens, headers, or secrets in logs/chat
- No external network calls
- TLS: default (for future, TSD silent)

## 13. Milestones and Build Order

1. Project skeleton, lint/test-OK, `main.py` runs, health endpoints
   - DoD: Can run and hit `/health/live`, `/health/ready`, basic app bootstrap passes pytest
2. Data models and SQLite DDL migrated (migrations/README)
   - DoD: All tables as per TSD created
3. Domain schemas and repository stubs for all entities
   - DoD: Models/schemas defined, repositories stubbed, basic DB round trip
4. Service/business logic stubs for all core flows (quote, policy, claim, audit)
   - DoD: All validators and rule hooks present
5. Exposed REST routers with Pydantic validation
   - DoD: API passes validation suite
6. Single-page HTML/JS frontend stub linked
   - DoD: User can load SPA
7. Audit logging cross-cutting
   - DoD: Every operation passes sequential logging
8. Test coverage for all paths
   - DoD: All rules, error cases, and workflow validated; pytest suite green
9. Deployment: Docker/docker-compose build/test
   - DoD: Runs as container, healthcheck OK, no broken layers

## 14. Risks and Open Questions

**Risks:**
- SQLite performance in concurrent use (local only, mitigated)
- SPA frontend complexity without external libs (mitigated by simplicity)
- Missing business logic for complex rating (doc open question)
- Policy/claim mutual exclusion boundary in UI/API (test design mitigates)

**Open Questions:**
- Rating formula or factor for premium calculation (doc open, TSD silent)
- Any additional coverage or loss types needed beyond requirements
- Deductible logic for future (TSD assumes out-of-scope, see ADR)
- Regulatory retention/backup needs (TSD silent)
- Test coverage target/threshold (TSD silent)

## 15. Diagrams

### Architecture Flow

```mermaid
flowchart TD
  subgraph spa["Frontend (HTML/JS SPA)"]
    ui["User Interface"]
  end
  ui --> apigw["FastAPI Gateway"]
  apigw --> quote["Quote Service"]
  apigw --> policy["Policy Service"]
  apigw --> claim["Claim (FNOL) Service"]
  quote --> db["SQLite Database"]
  policy --> db
  claim --> db
  apigw -.-> audit["Audit Log"]
  db <--> audit
```

### Module Dependency Flow

```mermaid
flowchart TD
  quote["Quote Service"] --> policy["Policy Service"]
  policy --> claim["Claim Service"]
  quote --> db["SQLite DB"]
  policy --> db
  claim --> db
  claim --> adjuster["Adjuster"]
  quote --> audit["Audit Log"]
  policy --> audit
  claim --> audit
```

---
# END PLAN.md
