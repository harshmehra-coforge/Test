# Property & Casualty Insurance Broker Portal — Implementation Plan

## 1. Scope and traceability
This scaffold implements the Architect TSD and upstream requirements for customer management, submission intake, local multi-product quote generation, coverage comparison, quote selection, policy binding, policy inquiry, and FNOL claim registration. Business identifiers are retained in module docstrings and route tags: BR-1 through BR-7 and NFR-DATA-01/NFR-AUD-01. The MVP uses deterministic local quote rules because external integrations are explicitly out of scope.

## 2. Stack and rationale
- Python 3.11+, FastAPI, and Pydantic v2: typed REST contracts and OpenAPI generation.
- SQLite via the standard-library `sqlite3` module: zero-service persistence matching the TSD; foreign keys and explicit transactions are enabled.
- Layering: API routes -> services -> repositories -> SQLite, with schemas shared only at the contract boundary.
- Static HTML/JavaScript SPA served by FastAPI: no frontend build tool or authentication, consistent with constraints.
- pytest/httpx: unit and API integration skeleton; Docker packages a single process and `/data/portal.db` volume.

## 3. Module breakdown
- `app/main.py`: application factory, static serving, exception and health wiring.
- `app/core/`: environment settings, database connection, timestamps, and errors.
- `app/models/`: Pydantic request/response contracts and domain enums.
- `app/repositories/`: SQL persistence interfaces and concrete SQLite repositories.
- `app/services/`: customer, submission, quote/comparison, policy, and claim workflows.
- `app/api/routes/`: REST controllers matching TSD section 7.1.
- `app/db/schema.sql`: normalized SQLite DDL for Customer, Submission, Quote, CoverageTerm, Policy, and Claim.
- `app/static/`: single-page broker workflow shell.
- `tests/`: mirrored API/service/persistence and end-to-end lifecycle skeleton.

## 4. Target tree
```text
portal/
  app/
    __init__.py
    main.py
    core/__init__.py
    core/config.py
    core/database.py
    core/errors.py
    models/__init__.py
    models/schemas.py
    repositories/__init__.py
    repositories/sqlite.py
    services/__init__.py
    services/workflows.py
    api/__init__.py
    api/dependencies.py
    api/routes/__init__.py
    api/routes/customers.py
    api/routes/submissions.py
    api/routes/quotes.py
    api/routes/policies.py
    api/routes/claims.py
    db/schema.sql
    static/index.html
    static/app.js
  tests/
    conftest.py
    test_customers.py
    test_submissions.py
    test_quotes.py
    test_policies.py
    test_claims.py
    test_lifecycle.py
  requirements.txt
  pyproject.toml
  Dockerfile
  .dockerignore
  .env.example
  README.md
  PLAN.md
```

## 5. API and persistence contracts
- `POST/GET /customers`, `GET/PUT /customers/{id}`, and customer association endpoints.
- `POST/GET/PUT /submissions/{id}`, `POST /submissions/{id}/generate-quotes`, and quote listing.
- `GET /quotes/{id}`, `GET /quotes?submission_id=`, `POST /quotes/compare`, `POST /quotes/{id}/select`.
- `POST/GET /policies` and `GET /policies/{id}`.
- `POST/GET /claims` and `GET /claims/{id}`.
- Errors use `{error, details, br_ref}`; timestamps are UTC ISO-8601 strings. Binding and FNOL writes are atomic and reject invalid foreign keys.

## 6. Build order
1. Create schema, settings, connection lifecycle, and repository primitives.
2. Add typed contracts and domain error mapping.
3. Implement customer and submission persistence/validation.
4. Implement deterministic quote generation, terms, comparison, and selection.
5. Implement transactional policy binding and FNOL registration.
6. Wire routes, static SPA, health endpoint, and OpenAPI.
7. Add contract, negative, integrity, and full lifecycle tests.
8. Build Docker image and validate writable SQLite volume and trusted-network limitation.

## 7. Key risks and explicit assumptions
- No auth/RBAC is intentional; deploy only on a trusted network and do not treat this as production-secure.
- Product, status, rating, retention, and jurisdiction rules are MVP assumptions pending TSD/BRD open questions. They are centralized in service constants for replacement.
- SQLite is single-instance and low-concurrency; migrate repositories to PostgreSQL for scale.
- No carrier, payment, document, notification, or claims-system integration is included.

## 8. Dependency diagram
```mermaid
flowchart TD
    Browser[SPA HTML JavaScript]
    API[FastAPI API routes]
    Services[Domain services and validation]
    Repos[SQLite repositories]
    DB[(SQLite database)]
    Browser -->|HTTP JSON| API
    API --> Services
    Services --> Repos
    Repos --> DB
    Services --> Models[Typed domain schemas]
```

## 9. Definition of scaffold completion
Every file in the target tree is saved, importable or valid for its packaging format, and contains typed signatures, docstrings, and TODO markers where production business logic remains. Tests are intentionally executable skeletons rather than a claim of complete business-logic coverage.
