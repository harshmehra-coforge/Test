# Technical Specification Document: Multi-Agent Application Delivery Workflow

**Date:** 2026-12-17  
**Version:** 1.0  
**Status:** Draft  
**Mode:** STANDARD

## Document Approach

### Project profile
- Workflow-orchestration system coordinating a five-step agent delivery flow.
- Synchronous REST status/control APIs with file-based artifact handoffs.
- External integrations: Jira publication and GitHub repository publication.
- Durable metadata, revision history, and audit traceability are core concerns.
- No regulated domain or supplied performance baseline exists; numeric targets below are architecture acceptance targets.

### Technology stack
Azure-managed deployment using Python/FastAPI, Azure Container Apps, PostgreSQL Flexible Server, Azure Blob Storage, Azure Key Vault, Entra ID, Application Insights/OpenTelemetry, and managed Jira/GitHub adapters. This stack is selected from the architect defaults because the BRD specifies no technology.

### Mode and tailoring
STANDARD mode applies because the system has 8 major modules, two external integrations, durable workflow state, and security/audit requirements.

| Topic | Decision | Signal |
|---|---|---|
| Workflow lifecycle | Included; state model and transition rules | BRD §7.1, BR-1.1.3 |
| Artifact and handoff design | Included; metadata, revision, and package contracts | BR-3.1.1–BR-4.1.2 |
| External integration contracts | Included; Jira and GitHub validation/publication | BR-5.1.1–BR-6.1.3 |
| Data design | Included; PostgreSQL plus Blob Storage | BR-3.1.1, NFR-DATA-01 |
| Event broker | Omitted; ordered orchestration can be implemented with durable commands and polling | No broker requirement in BRD |
| Multi-tenancy | Omitted; tenant isolation is not specified | No tenant requirement |
| Migration | Omitted; no legacy system is identified | No migration signal |

## 1. Purpose, Scope and Architectural Baseline

### 1.1 Purpose

Provide a production-ready control plane for registering, executing, handing off, tracking, and publishing outputs from the BA → PO → Architect → Developer flow while preserving truthful status and end-to-end traceability.

### 1.2 Scope

**In scope:** five ordered workflow steps; known ownership for BA, PO, Architect, and Developer; unresolved fifth-step role representation; step execution metadata; artifact storage and revisioning; handoff packages; status reporting; destination validation; Jira and GitHub publication; audit and operational telemetry.

**Out of scope:** application-domain business logic, generated application source code, downstream agents’ deliverables, arbitrary Jira issue creation, and assigning an unsupported owner to the fifth step.

### 1.3 Architecture assumptions

- **A-01:** The fifth workflow step is persisted with `role_status = unresolved` until the workflow owner supplies its role; it cannot execute.
- **A-02:** The authoritative shared workspace is represented by Blob Storage, with PostgreSQL holding metadata and immutable content references.
- **A-03:** Publication is explicit and destination-specific; Jira and GitHub outcomes are independent.
- **A-04:** “Approved” means the workflow coordinator or requester has accepted a completed deliverable; no separate approval service is introduced.
- **A-05:** Initial target capacity is 50 concurrent workflows, 10 step executions per second, and 1,000 publication actions per hour.

### 1.4 Key decisions

| Decision | Choice | Rationale | ADR |
|---|---|---|---|
| Runtime | FastAPI on Azure Container Apps | Stateless APIs, managed scaling, async I/O | ADR-001 |
| Metadata store | PostgreSQL Flexible Server | Relational integrity across workflow, handoff, revision, and publication records | ADR-002 |
| Artifact store | Azure Blob Storage with immutable versioned objects | Efficient Markdown/document storage without bloating transactional rows | ADR-003 |
| Orchestration | Durable command/state model in the control plane | Preserves ordered execution and supports resume without requiring a broker | ADR-004 |
| Identity | Entra ID OAuth2/OIDC with managed identities | Centralized identity and least privilege | ADR-005 |
| External writes | Isolated Jira/GitHub adapters | Prevents vendor-specific concerns from entering domain modules | ADR-006 |

### 1.5 System architecture

```mermaid
flowchart LR
    subgraph edge["Experience"]
        user["Requester"]
        ui["Workflow Status UI"]
    end
    subgraph control["Workflow Control"]
        api["Workflow API"]
        orch["Orchestrator"]
        handoff["Handoff Manager"]
        registry["Deliverable Registry"]
    end
    subgraph agents["Agent Execution"]
        ba["BA Agent"]
        po["PO Agent"]
        arch["Architect Agent"]
        dev["Developer Agent"]
    end
    subgraph integrations["Publication Integrations"]
        jira["Jira Adapter"]
        gh["GitHub Adapter"]
    end
    subgraph data["Managed Data"]
        sql[("PostgreSQL")]
        blob[("Azure Blob Storage")]
        kv[("Key Vault")]
    end
    user --> ui
    ui --> api
    api --> orch
    orch --> ba
    orch --> po
    orch --> arch
    orch --> dev
    orch --> handoff
    handoff --> registry
    registry --> sql
    registry --> blob
    api --> jira
    api --> gh
    jira --> kv
    gh --> kv
```

### 1.6 Component responsibilities

| Component | Responsibility | State | Failure behavior |
|---|---|---|---|
| Workflow API | Authenticated commands and status queries | Stateless | Return RFC 9457 problem response; no state mutation on validation failure |
| Orchestrator | Sequence five steps, enforce prerequisites, manage retries | Durable workflow/step rows | Mark step blocked or failed with reason |
| Agent adapters | Invoke registered BA, PO, Architect, Developer capabilities | Stateless | Timeout after 15 minutes; record failure and preserve partial output |
| Handoff Manager | Build and validate source-to-target handoff packages | Stateless plus persisted package record | Reject inaccessible/incomplete source |
| Deliverable Registry | Register content, revisions, status, ownership, and trace links | PostgreSQL | Transaction rollback on metadata failure |
| Artifact Store | Store immutable Markdown and related generated artifacts | Blob Storage | Retry 3 times with exponential backoff; retain local metadata |
| Publication Coordinator | Validate approval and destination before invoking adapter | Stateless plus publication record | Independent failure per destination |
| Jira/GitHub adapters | Encapsulate vendor API calls and idempotency | Stateless | Redacted error, bounded retry, no false success |
| Status UI | Show five steps and independent publication outcomes | Client-side view | Never display cached data older than 60 seconds as current |

## 2. Workflow Lifecycle and Runtime Flows

### 2.1 Step model

The workflow is created with exactly five ordered `WorkflowStep` records. Step 1 is `BA`; steps 2–4 are `PO`, `ARCHITECT`, and `DEVELOPER`; step 5 is `UNRESOLVED` and is visible but not executable until assigned. A step can be `PENDING`, `IN_PROGRESS`, `AWAITING_HANDOFF`, `COMPLETED`, `BLOCKED`, or `FAILED`.

Completion requires a persisted deliverable with a content hash, producer, revision, and location. A downstream step may read only the latest completed revision explicitly referenced by its handoff package.

### 2.2 State transitions

```mermaid
stateDiagram-v2
    [*] --> Initiated
    Initiated --> InProgress: steps registered
    InProgress --> AwaitingHandoff: deliverable completed
    InProgress --> Blocked: missing input
    InProgress --> Failed: execution error
    AwaitingHandoff --> InProgress: next step accepted
    AwaitingHandoff --> Blocked: artifact unavailable
    InProgress --> ReadyForPublication: requested output approved
    ReadyForPublication --> Published: destination write succeeds
    ReadyForPublication --> Failed: destination write fails
    Blocked --> InProgress: blocker resolved
    Failed --> InProgress: controlled retry
    Published --> [*]
```

A retry is allowed only for a failed execution or failed publication, is capped at three attempts per operation, and uses exponential backoff of 30 seconds, 2 minutes, and 10 minutes. A fourth failure remains `FAILED` and requires an explicit resume command.

### 2.3 Primary execution and publication flow

```mermaid
sequenceDiagram
    participant R as Requester
    participant O as Orchestrator
    participant A as Agent
    participant H as Handoff Manager
    participant S as Artifact Store
    participant J as Jira Adapter
    participant G as GitHub Adapter
    R->>O: Submit application request
    O->>A: Execute ordered step
    A->>S: Persist deliverable and metadata
    A-->>O: Step completed or blocked
    O->>H: Create handoff package
    H->>A: Provide authoritative prior artifact
    R->>O: Request publication
    O->>J: Validate destination and publish
    J-->>O: Publication result
    O->>G: Validate destination and publish
    G-->>O: Publication result
    O-->>R: Independent Jira/GitHub outcomes
```

### 2.4 Handoff rules

1. The source step must be `COMPLETED`; otherwise the package is marked `NOT_READY`.
2. The package records source workflow, source step, source deliverable revision, target step, requirement IDs, SHA-256 content hash, and creation timestamp.
3. The target agent receives a read-only reference to the source artifact and may create a new revision, never mutate the source revision.
4. Missing or conflicting requirements are recorded as `BLOCKER` records linked to the target step.
5. Handoff acceptance is idempotent using `handoff_id` and target-step version.

## 3. Interfaces and Contracts

### 3.1 REST API

Base path: `/api/v1`; JSON; OAuth2 bearer token; `Idempotency-Key` required for commands that create or mutate state.

| Method | Path | Purpose | Success | Key errors |
|---|---|---|---|---|
| POST | `/workflows` | Create five-step workflow from request | `201` with `workflow_id` | `400` invalid request, `409` duplicate idempotency key |
| GET | `/workflows/{id}` | Retrieve workflow and all step statuses | `200` | `404` unknown workflow, `503` status store unavailable |
| POST | `/workflows/{id}/steps/{stepId}/execute` | Start or resume an eligible step | `202` | `409` prerequisite not complete, `422` unresolved role |
| POST | `/workflows/{id}/handoffs` | Create/accept handoff package | `201` | `409` source not complete, `404` artifact missing |
| GET | `/workflows/{id}/deliverables` | List revisions and current candidates | `200` | `404` unknown workflow |
| POST | `/workflows/{id}/publications` | Publish selected deliverable to one destination | `202` | `422` not approved/destination invalid, `409` already in progress |
| GET | `/workflows/{id}/publications` | Retrieve independent destination results | `200` | `503` publication records unavailable |

All errors use `application/problem+json` with `type`, `title`, `status`, `detail`, `instance`, `correlation_id`, and optional `retry_after_seconds`. Secrets, access tokens, and raw vendor error payloads are never returned.

### 3.2 Jira adapter contract

The adapter first lists accessible projects and supported issue types, then validates the requested project and type. It creates one issue containing the selected architecture document, metadata, trace reference, and a link to the immutable artifact. The adapter uses a request fingerprint `(workflow_id, deliverable_revision, project_key, issue_type)` to prevent duplicate issues. Success stores Jira issue key and URL; a timeout is `UNKNOWN` until reconciled by a read-back query, not treated as failure or success.

### 3.3 GitHub adapter contract

The adapter validates repository access, branch existence, and target path before writing `docs/architecture/TSD.md`. It creates or updates the selected file using a commit message containing the workflow and revision IDs. Branch protection or pull-request requirements are honored by returning a `REVIEW_REQUIRED` result with no success claim. The commit SHA and file URL are persisted only after GitHub confirms the write.

### 3.4 Data design

PostgreSQL uses UUID primary keys, UTC timestamps, optimistic version columns, and foreign keys. Artifact bytes are stored in Blob Storage; metadata contains `blob_uri`, `sha256`, MIME type, byte count, and revision.

| Entity | Important fields | Keys/indexes | Retention |
|---|---|---|---|
| Workflow | `id`, request hash, status, created/updated timestamps | PK `id`; index `(status, updated_at)` | 7 years |
| WorkflowStep | `id`, workflow ID, sequence, role, status, attempt count | Unique `(workflow_id, sequence)`; index `(workflow_id, status)` | 7 years |
| Deliverable | `id`, step ID, type, revision, status, hash, blob URI | Unique `(step_id, revision)`; index `(workflow_id, type, status)` | 7 years |
| Handoff | `id`, source/target step, source revision, status, package hash | Unique `(source_revision, target_step)` | 7 years |
| Publication | `id`, deliverable revision, destination, status, external ref, idempotency key | Unique `(deliverable_id, destination, idempotency_key)` | 7 years |
| AuditEvent | `id`, workflow ID, actor, action, correlation ID, redacted metadata | Index `(workflow_id, occurred_at)` | 7 years |
| Blocker | `id`, step ID, category, detail, status | Index `(step_id, status)` | 7 years |

Blob containers are private, encrypted with customer-managed keys, versioned, and soft-deleted for 30 days. Object paths use `workflows/{workflow_id}/steps/{step_id}/deliverables/{deliverable_id}/rev-{revision}.md`; content is immutable after upload. PostgreSQL backups use point-in-time restore with 35-day retention.

### 3.5 Traceability

Requirement IDs from the BRD are carried in `Handoff.requirement_ids` and `Deliverable.trace_links`. Every completed step must link to its source request and input revisions. Every publication must link to one deliverable revision and store destination outcome. A nightly integrity job checks referential completeness and reports orphaned or missing links.

## 4. Security, Deployment and Resilience

### 4.1 Identity and authorization

Entra ID provides OAuth2/OIDC authentication. API scopes are `workflow.read`, `workflow.execute`, `workflow.publish`, and `workflow.admin`. The API validates issuer, audience, signature, expiry, and scopes; clock skew is limited to 60 seconds. Agents use managed identities and do not receive requester tokens.

| Role | Permissions |
|---|---|
| Requester | Read own workflows; submit and execute; request publication |
| Workflow Operator | Read all workflows; resume blocked/failed steps; no secret access |
| Integration Owner | Validate destinations and authorize adapter configuration |
| Administrator | Manage workflow definitions and retention; audited break-glass access |
| Agent identity | Read assigned handoff package; write own deliverable; no publication credential access |

Blob and PostgreSQL access uses private endpoints and managed identities. Jira/GitHub credentials are stored only in Key Vault, accessed by adapter identities, rotated every 90 days, and excluded from logs. TLS 1.2+ is mandatory in transit; Azure Storage and PostgreSQL use AES-256 at rest. Request and artifact content is classified as internal; sensitive values found in integration errors are redacted using token, password, and secret patterns.

### 4.2 Deployment topology

```mermaid
flowchart LR
    subgraph internet["Internet"]
        client["Requester Browser"]
    end
    subgraph azure["Azure"]
        front["Application Gateway"]
        apps["Container Apps Environment"]
        api["Workflow API"]
        worker["Orchestrator Worker"]
        adapters["Publication Adapters"]
        db[("PostgreSQL Flexible Server")]
        blob[("Blob Storage")]
        vault[("Key Vault")]
        monitor["Azure Monitor and Application Insights"]
    end
    jira(("Jira"))
    github(("GitHub"))
    client -->|"HTTPS"| front
    front -->|"HTTPS"| api
    api -->|"command"| worker
    worker -->|"SQL"| db
    worker -->|"artifact"| blob
    adapters -->|"secret read"| vault
    adapters -->|"HTTPS"| jira
    adapters -->|"HTTPS"| github
    api -->|"telemetry"| monitor
    worker -->|"telemetry"| monitor
    adapters -->|"telemetry"| monitor
```

Environments are isolated Azure subscriptions or resource groups for development, staging, and production. GitHub Actions uses federated workload identity, Terraform plans require review, and production deployment uses blue/green Container Apps revisions. Database schema changes use backward-compatible migrations before application rollout.

### 4.3 Reliability and disaster recovery

- API and workers run with minimum two replicas across availability zones where supported.
- PostgreSQL uses zone-redundant high availability and point-in-time restore.
- Blob Storage uses locally redundant storage in primary and geo-redundant replication for production.
- RTO is 60 minutes; RPO is 15 minutes for metadata and 1 hour for artifact replication.
- Publication writes are idempotent and reconciled after timeout by querying the external system.
- A failed destination does not block the other destination or delete the local artifact.
- Health probes: liveness every 10 seconds, readiness every 15 seconds; remove an instance after three consecutive failures.

### 4.4 Quantified NFRs

| ID | Target | Design mechanism | Verification |
|---|---|---|---|
| NFR-PERF-01 | `GET /workflows/{id}` p95 ≤ 300 ms and p99 ≤ 800 ms at 50 concurrent workflows | Indexed PostgreSQL reads, bounded response payload, connection pool | 30-minute load test at 20 requests/second |
| NFR-PERF-02 | Command acknowledgement p95 ≤ 500 ms; agent execution is asynchronous | Queue-like durable worker claim and `202` responses | API load test at 10 commands/second |
| NFR-THROUGHPUT-01 | Sustain 10 step commands/second and 1,000 publication actions/hour | Stateless replicas, pooled DB, adapter concurrency limits | Soak test for 2 hours |
| NFR-AVAIL-01 | API and status availability 99.9% monthly; publication control plane 99.5% | Multi-replica deployment, zone HA, health probes | Azure Monitor monthly SLO calculation |
| NFR-DATA-01 | 100% of completed deliverables have owner, revision, hash, source, status, and location | Transactional registry plus integrity job | Automated invariant checks on every write and nightly scan |
| NFR-AUD-01 | 100% of state changes and publication attempts have actor, time, correlation ID, and outcome; retain 7 years | Append-only audit events and immutable artifact versions | Audit completeness query and quarterly review |
| NFR-SEC-01 | 0 secrets in persisted artifacts/logs; 100% external writes use authorized adapter identities | Key Vault, managed identity, redaction, secret scanning | CI secret scan and quarterly penetration test |
| NFR-DR-01 | RTO ≤ 60 minutes, RPO ≤ 15 minutes for metadata | Zone HA, PITR, geo-replication, restore runbook | Quarterly restore exercise |
| NFR-COST-01 | Baseline production infrastructure ≤ USD 1,500/month excluding Jira/GitHub licensing and agent inference costs | Consumption-based Container Apps, modest PostgreSQL tier, lifecycle policies | Monthly cost report with 15% alert threshold |

## 5. Operations and Delivery

### 5.1 CI/CD gates

Pull requests run formatting, static analysis, unit tests, API contract tests, migration validation, dependency vulnerability scanning, secret scanning, and Terraform plan. Staging runs integration tests against Jira/GitHub sandboxes or mocked adapters. Production requires two reviewers, a successful staging run, and an approved migration plan.

### 5.2 Operational runbooks

| Condition | Automatic action | Operator action |
|---|---|---|
| Agent timeout | Mark failed, preserve partial artifacts, schedule bounded retry | Inspect correlation trace; resume or resolve blocker |
| Missing artifact | Mark handoff blocked; do not invoke target agent | Restore/read-check Blob object; create corrected revision |
| Jira/GitHub timeout | Mark outcome unknown; perform read-back reconciliation | Confirm external reference before retry |
| Database unavailable | Readiness failure; stop new commands | Restore service or fail over; verify RPO |
| Secret access denied | Fail adapter operation and alert | Correct Key Vault role; never copy secrets into config |

### 5.3 Delivery phases

1. **Foundation:** workflow schema, five-step registration, status API, Blob/PostgreSQL persistence.
2. **Handoffs:** agent adapter contracts, revisioning, blocker model, traceability validation.
3. **Publication:** Jira and GitHub adapters, destination validation, idempotency and reconciliation.
4. **Hardening:** security review, load testing, restore exercise, operational dashboards, and production rollout.

## 6. Observability

All components emit OpenTelemetry traces and structured JSON logs with `correlation_id`, `workflow_id`, `step_id`, `deliverable_id`, actor class, operation, outcome, and duration. Artifact contents, bearer tokens, and vendor credential values are never logged.

| Signal | What is measured | Tool | SLI / SLO or threshold | Alert and action |
|---|---|---|---|---|
| Metrics | API latency, request rate, 4xx/5xx, worker queue age, step duration, DB pool saturation, Blob failures, adapter success rate | OpenTelemetry + Application Insights/Azure Monitor | API p95 ≤300 ms; availability ≥99.9%; queue age p95 ≤60 s | Page on 5-minute error rate >2% or availability burn rate >2x |
| Logs | State transitions, validation failures, blocked reasons, publication outcomes, security denials | Azure Monitor Logs | 100% state changes correlated; retention 30 days hot | Alert on >5 blocked transitions/hour per workflow or secret-redaction event |
| Traces | Request → orchestration → agent → artifact → adapter call | OpenTelemetry/Application Insights | ≥95% sampled traces for errors and 10% baseline traces | Alert on external call p95 >2 s or missing child spans |
| Audit | Actor, action, prior/new status, revision, destination, result | PostgreSQL append-only audit table | 100% completed workflow transitions represented | Daily integrity query; ticket on any orphan event |
| Capacity | CPU, memory, DB connections, storage growth, Key Vault throttling | Azure Monitor | CPU <70%, DB connections <70%, storage growth <20 GB/month | Scale or review capacity at threshold |

Dashboards: workflow health, handoff blockers, publication outcomes, API SLO, and infrastructure saturation. Alerts route to the workflow operator on-call; every alert links to the relevant runbook in §5.2.

## 7. Scalability and Capacity

| Component | Scaling dimension | Strategy | Trigger and limits | Bottleneck and mitigation |
|---|---|---|---|---|
| Workflow API | Requests/second | Horizontal Container Apps replicas | CPU >70% or concurrent requests >100 for 5 min; min 2, max 10 replicas | DB pool; cap each replica at 20 connections |
| Orchestrator worker | Active steps | Horizontal replicas with optimistic claims | Unclaimed work age >60 s or CPU >65%; min 2, max 10 | Agent/provider rate limits; per-agent concurrency 20 |
| Publication adapters | External calls | Separate adapter replicas and circuit breakers | In-flight calls >50 or error rate >5%; min 2, max 6 | Vendor throttling; token bucket at 5 requests/sec per destination |
| PostgreSQL | Transactions and records | Vertical tier plus read replicas if needed | CPU >65%, connections >70%, p95 query >100 ms; primary 4 vCPU/16 GB baseline | Hot indexes; partition AuditEvent monthly after 10 million rows |
| Blob Storage | Artifact volume | Managed elastic storage and lifecycle tiering | >20 GB/month or >80% account quota | Lifecycle to cool tier after 90 days; 30-day soft delete |
| Status UI | Concurrent viewers | CDN/static hosting and API caching | >100 requests/sec or cache hit <70% | Cache only read views for 30 seconds; no stale command state |

### 7.1 Capacity estimate

At 50 concurrent workflows, five steps each, and an average of 20 revisions per workflow, the system stores approximately 1,000 deliverables per workflow cohort. Assuming 250 KB average Markdown artifact size, 1,000 completed workflows/month produce 5 GB of artifact data/month and approximately 100,000 metadata rows including audit events. The initial 4-vCPU PostgreSQL tier supports the 10-command/second target with indexed queries; load testing must demonstrate p95 query latency below 100 ms before production approval.

The design remains stateless at API and worker tiers. PostgreSQL is the consistency boundary; Blob Storage is the content boundary. No cross-system distributed transaction is attempted. Publication state is reconciled through idempotency keys and read-back queries.

## 8. Module Dependencies

| Module | Responsibility | Internal dependencies | External dependencies | Type | Failure impact and fallback |
|---|---|---|---|---|---|
| Workflow API | Authenticated REST commands/queries | Orchestration, Registry | Entra ID, PostgreSQL | sync/data | Commands unavailable; status reads fail closed |
| Orchestration | Ordered step execution and retries | Handoff, Registry | Agent adapters | sync | Workflow pauses at current step |
| Handoff Manager | Validate and transfer source context | Registry | Blob Storage | data | Target remains blocked; source preserved |
| Deliverable Registry | Metadata and trace links | none | PostgreSQL | data | No completion/publication claim without commit |
| Artifact Store adapter | Immutable content persistence | Registry | Blob Storage | data | Retry; retain metadata failure state |
| Publication Coordinator | Approval and destination policy | Registry | Jira/GitHub adapters | sync | One destination can fail independently |
| Jira Adapter | Jira validation and issue creation | Publication Coordinator | Jira REST API, Key Vault | sync | Mark failed/unknown; reconcile |
| GitHub Adapter | Repository validation and file write | Publication Coordinator | GitHub API, Key Vault | sync | Mark failed/review-required; retain local artifact |
| Status UI | Progress and outcome display | Workflow API | Static hosting | sync | Show unavailable, never stale success |

```mermaid
flowchart LR
    subgraph api["API Layer"]
        workflow["Workflow API"]
        status["Status Query"]
    end
    subgraph domain["Domain Layer"]
        orchestration["Orchestration"]
        handoffs["Handoff Manager"]
        registry["Deliverable Registry"]
        publication["Publication Coordinator"]
    end
    subgraph infra["Infrastructure Layer"]
        db[("PostgreSQL")]
        store[("Blob Storage")]
        jira(("Jira"))
        github(("GitHub"))
        secrets(("Key Vault"))
    end
    workflow -->|"in-process"| orchestration
    status -->|"in-process"| registry
    orchestration -->|"in-process"| handoffs
    orchestration -->|"in-process"| registry
    publication -->|"data"| registry
    handoffs -->|"data"| store
    registry -->|"SQL"| db
    publication -->|"REST"| jira
    publication -->|"REST"| github
    publication -->|"secret read"| secrets
```

## 9. Requirements Traceability, Risks and Assumptions

| Requirement | Addressed in | Design element |
|---|---|---|
| BR-1.1.1 | §2.1, §7 | Exactly five ordered steps; unresolved fifth role is explicit |
| BR-1.1.2 | §2.1–2.4 | BA output is authoritative handoff input to downstream steps |
| BR-1.1.3 | §2.2, §3.1 | Durable step states and status API |
| BR-2.1.1 | §3.4 | Deliverable and artifact model supports Markdown BRD |
| BR-2.1.2 | §2.4, §3.5 | Requirement IDs carried in handoff and trace links |
| BR-2.1.3 | §2.4, §5.2 | Blocker/open-question preservation |
| BR-3.1.1 | §2.4, §3.1 | Handoff package and read-only artifact reference |
| BR-3.1.2 | §3.5 | Source request and revision IDs retained |
| BR-4.1.1 | §3.4 | Registry metadata and immutable Blob object |
| BR-4.1.2 | §2.1, §3.1 | Explicit lifecycle states and publication prerequisite |
| BR-5.1.1–BR-5.1.3 | §3.2, §4.3 | Validated Jira adapter and publication record |
| BR-6.1.1–BR-6.1.3 | §3.3, §4.3 | Validated GitHub adapter and commit record |
| NFR-AUD-01 | §3.5, §6 | Append-only audit events, seven-year retention |
| NFR-DATA-01 | §3.4, §7 | Transactional metadata plus immutable content |
| NFR-SEC-01 | §4.1 | Entra ID, Key Vault, managed identities, redaction |
| NFR-UX-01 | §3.1, §6 | Status and publication APIs expose understandable states |
| NFR-PERF-01 | §4.4, §7 | 300 ms p95 status target and indexed reads |
| NFR-AVAIL-01 | §4.3–4.4 | 99.9% API SLO and zone-redundant deployment |

### Risks and mitigations

| Risk | Impact | Likelihood | Mitigation |
|---|---|---|---|
| Fifth role remains unresolved | Workflow cannot complete all five steps | High | Persist visible unresolved step; block execution and alert workflow owner |
| Domain requirements are incomplete | Downstream outputs diverge | High | Preserve open questions/blockers; do not mark handoff ready until resolved or explicitly accepted |
| Jira/GitHub destination is unconfirmed | Incorrect or blocked external write | High | Require preflight validation and explicit destination selection |
| External API timeout after remote write | Duplicate publication or false status | Medium | Idempotency fingerprint, read-back reconciliation, `UNKNOWN` status |
| Artifact metadata/content divergence | Broken traceability | Medium | SHA-256 hashes, immutable objects, transactionally committed registry rows |
| Agent execution exceeds timeout | Stalled workflow | Medium | 15-minute timeout, bounded retry, partial artifact preservation, operator resume |
| Storage or database outage | Progress unavailable | Low | Zone HA, PITR, geo-replication, RTO/RPO exercises |

## 10. Architecture Decision Records

### ADR-001: Use FastAPI on Azure Container Apps
- **Status:** Accepted
- **Date:** 2026-12-17
- **Context:** The workflow requires authenticated low-latency status/control APIs and asynchronous agent commands under NFR-PERF-01 and NFR-THROUGHPUT-01.
- **Decision:** Use Python FastAPI services on Azure Container Apps, separating API and worker deployments.
- **Options considered:** AKS — stronger Kubernetes control but higher operations burden; App Service — simpler but less natural worker scaling; Container Apps — managed scaling and container separation with lower operational load.
- **Consequences:** FastAPI supports async integration calls and OpenAPI; Container Apps imposes platform-specific scaling configuration and less cluster-level control.
- **Related:** §1.4, §4.2, §7.

### ADR-002: Use PostgreSQL as the metadata system of record
- **Status:** Accepted
- **Date:** 2026-12-17
- **Context:** Workflow, steps, revisions, handoffs, publications, and audit events require referential integrity under NFR-DATA-01 and NFR-AUD-01.
- **Decision:** Use PostgreSQL Flexible Server with foreign keys, unique constraints, optimistic versioning, and indexed status queries.
- **Options considered:** Cosmos DB — elastic global scale but weaker relational trace constraints; Blob-only metadata — low cost but poor queryability and integrity; PostgreSQL — strong transactional model aligned to the domain.
- **Consequences:** Reliable traceability and SQL reporting; vertical scaling and connection management require monitoring.
- **Related:** §3.4, §7, ADR-003.

### ADR-003: Separate artifact bytes into versioned Blob Storage
- **Status:** Accepted
- **Date:** 2026-12-17
- **Context:** Deliverables are Markdown documents and revisions must remain immutable without inflating transactional metadata.
- **Decision:** Store content in private, versioned Blob Storage and retain only hash, URI, and metadata in PostgreSQL.
- **Options considered:** PostgreSQL large objects — transactional but increases database cost and backup size; Git-only storage — unsuitable before publication; Blob Storage — durable, scalable, and supports lifecycle policies.
- **Consequences:** Efficient artifact retention and content hashing; reads require two stores and must verify hash.
- **Related:** §3.4, §4.3.

### ADR-004: Use durable state orchestration without a mandatory message broker
- **Status:** Accepted
- **Date:** 2026-12-17
- **Context:** BRD requires ordered handoffs, but provides no event-broker requirement; initial capacity is 10 commands/second.
- **Decision:** Persist commands and claims in PostgreSQL, run idempotent workers, and use polling/backoff for pending work.
- **Options considered:** Service Bus — stronger queue semantics but adds infrastructure and operational surface; Event Hubs — optimized for streams, not per-workflow commands; durable DB-backed commands — sufficient for target capacity and simpler traceability.
- **Consequences:** Fewer components and simple audit queries; PostgreSQL is a throughput bottleneck at larger scale, at which point Service Bus can be introduced behind the worker interface.
- **Related:** §1.5, §2, §7.

### ADR-005: Use Entra ID and managed identities
- **Status:** Accepted
- **Date:** 2026-12-17
- **Context:** External publication must be authorized and credentials must not appear in artifacts or records under NFR-SEC-01.
- **Decision:** Use Entra ID for API OAuth2/OIDC and managed identities plus Key Vault for service-to-service secrets.
- **Options considered:** Static API keys in application settings — simpler but higher leakage/rotation risk; custom identity — flexible but duplicates platform security; Entra ID/managed identities — centralized and auditable.
- **Consequences:** Strong least privilege and rotation controls; initial tenant/app-role configuration is required.
- **Related:** §4.1, §4.4.

### ADR-006: Isolate Jira and GitHub behind adapters
- **Status:** Accepted
- **Date:** 2026-12-17
- **Context:** BR-5 and BR-6 require destination validation, external references, failure isolation, and truthful outcomes.
- **Decision:** Implement separate adapters behind a publication coordinator with idempotency and read-back reconciliation.
- **Options considered:** Direct vendor calls from orchestration — faster initially but couples core workflow to vendor APIs; one generic connector — less code but loses destination-specific validation; separate adapters — explicit contracts and independent failure handling.
- **Consequences:** More modules and contract tests; vendor changes remain localized.
- **Related:** §3.2–3.3, §4.3, §8.

## 11. Implementation Constraints and Open Decisions

The architecture intentionally does not assign the unresolved fifth role, invent application-domain requirements, select a Jira project/issue type, or select a GitHub repository/branch. Before production execution, the workflow owner must supply those values. The control plane can be implemented and tested with the unresolved step blocked and publication adapters configured against validated destinations.

## 12. Glossary

| Term | Meaning |
|---|---|
| Deliverable | Immutable agent-produced artifact plus registry metadata |
| Handoff package | Validated reference to a source deliverable revision and trace context |
| Publication | Explicit external write to Jira or GitHub |
| Revision | Immutable replacement of a deliverable produced by the same step |
| Unresolved step | Registered workflow position whose role is not supplied and cannot execute |
