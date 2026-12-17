# Engineering Plan

## 1. Context and scope

Purpose: scaffold the workflow control plane described by TSD v1.0, coordinating five ordered agent steps, immutable deliverable metadata, handoff packages, status reporting, and explicit Jira/GitHub publication outcomes.

In scope: workflow and step lifecycle, BRD-to-downstream handoff references, deliverable revisions, blockers, audit metadata, REST control/status APIs, health endpoints, Jira/GitHub adapter contracts, PostgreSQL/Blob abstractions, configuration, tests, Docker, and CI.

Out of scope: agent business logic, application-domain generation, the unresolved fifth role, actual Jira/GitHub credentials or destinations, and vendor writes from this scaffold.

Assumptions: the fifth step is persisted as `UNRESOLVED` and cannot execute (TSD §1.3 A-01); metadata is PostgreSQL and artifact bytes are Blob Storage (TSD §1.3 A-02); publication is explicit and independent per destination (TSD §1.3 A-03). TSD version used: 1.0, 2026-12-17.

## 2. Stack and rationale

- Python 3.11 + FastAPI async API: TSD §1.4/ADR-001.
- PostgreSQL via SQLAlchemy async interfaces: TSD §3.4/ADR-002; implementation dependency is a default scaffold choice because the TSD specifies PostgreSQL but not an ORM.
- Azure Blob Storage adapter boundary: TSD §3.4/ADR-003; SDK wiring remains TODO.
- PostgreSQL-backed durable command abstraction: TSD §1.4/ADR-004; no broker is introduced.
- Entra ID/OIDC boundary and Key Vault secret names: TSD §4.1/ADR-005; token verification and secret retrieval are interface stubs.
- pytest, Ruff, mypy, Docker, and GitHub Actions: default: TSD silent, aligned with TSD §5.1 and engineering defaults.

## 3. Architecture and layering

The dependency direction is `api -> service -> repository/model`; integrations are injected behind protocols. Routes validate request contracts and delegate to services. Services enforce lifecycle and prerequisite rules. Repositories own persistence boundaries. Adapters own Jira, GitHub, Blob, identity, and secrets. No business logic is implemented in this scaffold.

```mermaid
flowchart LR
    client["Requester"] --> api["Workflow API"]
    api --> orchestration["Orchestration"]
    orchestration --> handoff["Handoff Manager"]
    orchestration --> registry["Deliverable Registry"]
    registry --> postgres[("PostgreSQL")]
    handoff --> blob[("Azure Blob Storage")]
    api --> publication["Publication Coordinator"]
    publication --> jira["Jira Adapter"]
    publication --> github["GitHub Adapter"]
    jira --> keyvault["Key Vault"]
    github --> keyvault
```

## 4. Module breakdown

| TSD component | Scaffold module | Responsibility and public interfaces |
|---|---|---|
| Workflow API | `src/workflow_control/api/routes/workflows.py` | `POST /workflows`, status, execute, handoff, deliverables, publications; TSD §3.1 |
| Health probes | `src/workflow_control/api/routes/health.py` | `GET /health/live`, `GET /health/ready`; TSD §4.3 |
| Orchestrator | `src/workflow_control/services/orchestration.py` | Register five steps, enforce sequence, execute/resume contract; TSD §2 |
| Handoff Manager | `src/workflow_control/services/handoffs.py` | Validate source completion and create package; TSD §2.4 |
| Deliverable Registry | `src/workflow_control/services/deliverables.py` | Register revisions and trace metadata; TSD §3.4/§3.5 |
| Publication Coordinator | `src/workflow_control/services/publications.py` | Validate approval/destination and isolate outcomes; TSD §3.2–§3.3 |
| Domain contracts | `src/workflow_control/domain/` | Typed entities, enums, request/response schemas; TSD §2–§3.4 |
| Persistence | `src/workflow_control/repositories/` | Repository protocols and SQLAlchemy placeholder; TSD §3.4 |
| Integrations | `src/workflow_control/integrations/` | Jira/GitHub/Blob/Key Vault protocols; TSD §3.2–§3.3, §4.1 |
| Cross-cutting | `src/workflow_control/core/` | Settings, logging, errors, correlation IDs; TSD §4.1, §6 |

## 5. Target folder structure

```text
.github/workflows/ci.yml              # CI lint, test, build, scan stub
src/workflow_control/__init__.py      # Package metadata
src/workflow_control/main.py           # FastAPI factory and lifecycle
src/workflow_control/core/config.py    # Environment settings
src/workflow_control/core/logging.py   # Structured logger setup
src/workflow_control/core/errors.py    # Problem response and domain errors
src/workflow_control/domain/enums.py   # Lifecycle and destination enums
src/workflow_control/domain/models.py  # Domain entities
src/workflow_control/domain/schemas.py # API request/response schemas
src/workflow_control/repositories/interfaces.py # Persistence protocols
src/workflow_control/repositories/postgres.py    # SQL repository stub
src/workflow_control/services/orchestration.py   # Workflow/step service
src/workflow_control/services/handoffs.py        # Handoff service
src/workflow_control/services/deliverables.py    # Deliverable service
src/workflow_control/services/publications.py    # Publication service
src/workflow_control/integrations/jira.py         # Jira adapter protocol
src/workflow_control/integrations/github.py       # GitHub adapter protocol
src/workflow_control/integrations/blob.py         # Blob adapter protocol
src/workflow_control/integrations/key_vault.py   # Secret provider protocol
src/workflow_control/api/routes/health.py         # Health routes
src/workflow_control/api/routes/workflows.py      # Workflow routes
src/workflow_control/api/dependencies.py         # Dependency wiring
migrations/README.md                              # Forward-only migration policy
tests/conftest.py                                 # Shared fixtures
 tests/unit/test_orchestration.py                 # Orchestration test stub
 tests/unit/test_handoffs.py                      # Handoff test stub
 tests/unit/test_deliverables.py                  # Deliverable test stub
 tests/unit/test_publications.py                  # Publication test stub
 tests/api/test_health.py                         # Health test stub
 tests/api/test_workflows.py                      # Workflow API test stub
.env.example                                      # Configuration placeholders
pyproject.toml                                    # Pinned package/tool configuration
Dockerfile                                        # Hardened API image
.dockerignore                                     # Build exclusions
.gitignore                                        # Source-control exclusions
```

## 6. Configuration and secrets

Settings load once at startup and validate required values. Variables: `APP_ENV` (required, `development` default), `LOG_LEVEL` (optional, `INFO`), `DATABASE_URL` (required in deployed environments, placeholder locally), `BLOB_ACCOUNT_URL` (required in deployed environments), `BLOB_CONTAINER` (required, no production default), `AZURE_TENANT_ID` and `AZURE_AUDIENCE` (required when auth enabled), `KEY_VAULT_URL` (required in deployed environments), `JIRA_BASE_URL` and `GITHUB_API_URL` (optional until destinations are configured), `REQUEST_TIMEOUT_SECONDS` (optional, 15), `CORS_ALLOWED_ORIGINS` (optional, empty). See `.env.example`. Real secrets come from Key Vault/managed identity or CI secret storage; none are committed.

## 7. Data

PostgreSQL is the metadata system of record; Blob Storage holds immutable content (TSD §3.4). The scaffold models Workflow, WorkflowStep, Deliverable, Handoff, Publication, AuditEvent, and Blocker as typed domain records; SQL migrations are intentionally not generated because the TSD gives logical fields but no approved physical schema. `migrations/README.md` requires forward-only reviewed migrations before rollout. Required logical uniqueness follows TSD §3.4: workflow sequence, step revision, handoff source/target, and publication idempotency. Backup/PITR and 35-day metadata retention plus 30-day blob soft delete follow TSD §3.4.

## 8. API surface

Base `/api/v1`, JSON, OAuth2 bearer boundary, and `Idempotency-Key` for mutations (TSD §3.1). Routes: `POST /workflows`; `GET /workflows/{workflow_id}`; `POST /workflows/{workflow_id}/steps/{step_id}/execute`; `POST /workflows/{workflow_id}/handoffs`; `GET /workflows/{workflow_id}/deliverables`; `POST /workflows/{workflow_id}/publications`; `GET /workflows/{workflow_id}/publications`; health routes outside the base path. Errors use an RFC 9457-style problem schema with correlation ID. Pagination and exact authorization middleware are open implementation decisions; no invented domain fields are added.

## 9. Cross-cutting concerns

Use JSON structured logs with timestamp, level, module, correlation ID, workflow/step/deliverable IDs, operation, and outcome (TSD §6). Error handlers must redact secrets and vendor payloads. Outbound adapter calls use timeout and bounded exponential retry contracts (TSD §2.2, §4.3). Startup validates settings; shutdown closes resources. No event broker is scaffolded because TSD §1.4 explicitly omits one.

## 10. Testing strategy

pytest mirrors `src/`; `conftest.py` provides settings and app fixtures. Unit tests cover lifecycle validation, unresolved step blocking, handoff readiness, revision metadata, and independent publication results. API tests cover route wiring and health responses. Integration tests against PostgreSQL, Blob, Jira, and GitHub sandboxes are planned but not implemented. Coverage target is an open decision because the TSD sets no numeric threshold.

## 11. Build and deployment

Docker uses a pinned Python 3.11 slim digest placeholder policy, runs as non-root, exposes port 8000, and includes a health check for `/health/live`; final digest must be selected by release engineering. CI stages are lint, type check, unit test, build, secret scan, and image scan. Promotion is dev → staging → production with reviewed migrations and blue/green Container Apps revisions (TSD §4.2). Readiness is `/health/ready`; liveness is `/health/live`. Rollback uses the prior Container Apps revision and backward-compatible database migration policy.

## 12. Security checklist

Validate all input at route boundaries; use parameterized repository queries; use least-privilege managed identities; keep tokens, headers, secrets, and raw vendor errors out of logs and responses; require TLS for external calls; preserve immutable artifact hashes; isolate publication adapters; add secret scanning in CI (TSD §4.1, §5.1).

## 13. Milestones and build order

1. Foundation: package imports, settings, health routes, app factory, and CI; done when the service starts and health routes are wired.
2. Domain and persistence contracts: entities, schemas, repository protocols, and migration policy; done when lifecycle invariants have unit-test stubs.
3. Workflow/handoff/deliverables: service interfaces and route wiring; done when five-step registration and unresolved-step blocking are covered.
4. Publication: destination contracts and independent result persistence boundaries; done when Jira/GitHub validation and failure isolation tests are present.
5. Hardening: auth, telemetry, real adapters, load/restore/security testing; done when TSD NFR verification is signed off.

## 14. Risks and open questions

Risks: unresolved fifth role blocks full execution (TSD §9); destination values are unspecified; external timeout can create unknown outcomes; metadata/content divergence can break traceability; agent timeout can stall work. Mitigations are persisted blocked/unknown states, idempotency keys, content hashes, bounded retries, and operator resume.

Open questions: who owns step five; approval gates; retry/escalation/cancellation policy; workspace retention and file policy; Jira project/issue type; GitHub repository/branch/path and PR policy; publication scope; auth scopes/tenant configuration; physical database schema and migration tool; numeric test coverage target. Owners: workflow owner/requester, Jira administrator, GitHub repository owner, and security/release engineering as applicable. These do not block the contract scaffold, but block production integration.

## 15. Diagrams

The architecture diagram in §3 is the validated component/dependency diagram for this scaffold.
