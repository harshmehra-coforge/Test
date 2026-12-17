# Technical Specification Document — Workers' Compensation Insurance Management Web Application

**Date:** 2026-12-17  
**Version:** 1.0  
**Status:** Draft for architecture baseline  
**Architecture mode:** DEEP

## 1. Document Approach

### 1.1 Project profile

- Regulated transactional web application covering FNOL, claims investigation, benefits, reserves, payments, disputes, settlement, and closure.
- Multi-role workflow platform with synchronous REST APIs and asynchronous event-driven work orchestration.
- Sensitive personal, medical, financial, policy, and regulatory records requiring least privilege, immutable audit evidence, retention, and legal hold.
- External integration hub for policy sources, medical providers, finance/payment systems, identity, notifications, and regulators.
- Initial sizing assumption: 2,000 concurrent users, 25 requests/second sustained, 75 requests/second peak, 2 million claims over seven years, and 250 GB/year of documents.

### 1.2 Mode and technology basis

DEEP mode is selected because the system is regulated, handles money and medical data, includes at least seven bounded modules and six integration boundaries, and requires quantified resilience and audit controls. Azure managed services are used because no contrary technology constraint was supplied. The application runtime is Python/FastAPI, the browser is React, transactional data uses PostgreSQL, immutable/audit and reporting projections use Cosmos DB, documents use Blob Storage, asynchronous workflows use Service Bus, and identity uses Microsoft Entra ID.

### 1.3 Tailoring decisions

| Topic | Decision | Signal |
|---|---|---|
| Claims lifecycle and state model | Included, exhaustive | BR-3.x, BR-4.x, BR-5.x, Section 7 |
| Money movement and authority | Included, exhaustive | BR-5.1.x, OQ-10 |
| Medical privacy and compliance | Included, exhaustive | COMP-03, NFR-SEC-01 |
| Events and messaging | Included | Event-driven workflow and integration dependencies |
| Migration/cutover | Limited to a controlled import boundary | BRD states no legacy source was identified; OQ-17 remains open |
| Mobile-native design | Omitted | BRD scope is web application; A-01 |
| AI/ML | Omitted | No AI requirement |

## 2. Purpose, Scope, and Architectural Principles

### 2.1 Purpose

Provide a secure, auditable system of record and workflow platform for workers' compensation operations from FNOL through closure. The design directly addresses BR-1.1.1 through BR-8.1.4, COMP-01 through COMP-05, and NFR-PERF-01, NFR-SEC-01, NFR-AVAIL-01, NFR-COMP-01, NFR-UX-01, NFR-AUD-01, and NFR-DATA-01.

### 2.2 In scope

Party/employer/provider records; policies, coverage and endorsements; FNOL; assignment; investigation; medical evidence; benefits; reserves; payments; disputes; settlement; documents; communications; audit; operational/financial/regulatory reports; configurable workflow and access administration; and external integration adapters.

### 2.3 Out of scope

Jurisdiction-specific legal interpretation, medical diagnosis, underwriting methodology, mobile-native apps, call-center tooling, and legacy migration execution. Jurisdiction rules are represented through versioned configuration, not hard-coded legal advice.

### 2.4 Architectural principles

1. **Domain ownership:** each business module owns its write model; cross-module reads use APIs or projections, never shared table writes.
2. **Evidence first:** every material decision, authority check, financial mutation, access event, and external submission produces an auditable event.
3. **Privacy by design:** medical and personal data is isolated by classification and authorization context.
4. **Reliable integration:** external calls are idempotent, timeout-bounded, retried with backoff, and recoverable through queues and dead-letter handling.
5. **Configurable jurisdiction:** deadlines, forms, authority thresholds, benefits, licensing rules, and reporting definitions are effective-dated configuration approved by compliance.

### 2.5 Assumptions

- **A-01:** Web is the initial supported channel; responsive React supports desktop and tablet browsers.
- **A-02:** One insurer operating organization is the initial tenant; tenant identifiers are nevertheless retained to allow future tenancy.
- **A-03:** Initial production deployment uses one primary Azure region with paired-region backup; regulated data residency is validated per jurisdiction before go-live.
- **A-04:** External policy, finance, medical, identity, communication, and regulatory systems expose APIs or managed file/webhook interfaces; adapters isolate their differences.
- **A-05:** Initial targets are 99.95% monthly availability for core claims APIs, p95 read/write latency below 300 ms excluding external calls, p99 below 750 ms, and RPO 15 minutes/RTO 60 minutes.
- **A-06:** Seven-year operational record retention and ten-year immutable audit retention are design baselines until OQ-09/OQ-11 are resolved.

## 3. Architecture Overview

### 3.1 Logical architecture

```mermaid
flowchart LR
    subgraph edge["Web Experience"]
        web["React Web Application"]
        apim["Azure API Management"]
    end
    subgraph app["Application Services"]
        identity["Identity and Access"]
        party["Party and Policy Service"]
        claims["Claims Lifecycle Service"]
        finance["Benefits and Payments Service"]
        records["Documents and Audit Service"]
        reports["Reporting and Compliance Service"]
        workflow["Workflow and Rules Service"]
    end
    subgraph data["Managed Data"]
        pg[/"(#quot;#quot;Azure Database for PostgreSQL#quot;#quot;)"/]
        cosmos[/"(#quot;#quot;Azure Cosmos DB#quot;#quot;)"/]
        blob[/"(#quot;#quot;Blob Storage#quot;#quot;)"/]
        redis[/"(#quot;#quot;Azure Cache for Redis#quot;#quot;)"/]
        bus[/"(#quot;#quot;Azure Service Bus#quot;#quot;)"/]
    end
    subgraph external["External Systems"]
        financeExt(("Finance and Payment System"))
        medical(("Medical Providers"))
        regulator(("Regulatory Authorities"))
        comms(("Notification Provider"))
    end
    web --> apim
    apim --> identity
    apim --> party
    apim --> claims
    apim --> finance
    apim --> records
    apim --> reports
    party --> pg
    claims --> pg
    finance --> pg
    records --> blob
    records --> cosmos
    reports --> cosmos
    workflow --> bus
    claims -.->|"events"| bus
    finance -.->|"events"| bus
    bus --> workflow
    party --> redis
    claims --> medical
    finance --> financeExt
    claims --> comms
    reports --> regulator
```

### 3.2 Component responsibilities

| Component | Responsibility | Availability boundary |
|---|---|---|
| React web application | Role-specific case workspaces, forms, evidence views, reports, accessibility | Stateless browser assets |
| API Management | TLS termination, OAuth validation, quotas, version routing, correlation IDs | Regional gateway |
| Identity and Access | Entra ID integration, application roles, claims, access decisions, privileged access hooks | Entra dependency; cached authorization only for 5 minutes |
| Party and Policy | Employers, parties, providers, policy versions, coverage and effective dates | Transactional |
| Claims Lifecycle | FNOL, assignment, investigation, evaluation, state transitions | Transactional |
| Benefits and Payments | Benefits, reserves, authority, payment intents, reconciliation, settlement | Transactional plus async adapters |
| Documents and Audit | Blob object lifecycle, classification, versioning, audit append path, legal hold | Durable evidence path |
| Workflow and Rules | Assignment queues, deadlines, escalations, configurable jurisdiction rules | Queue-driven |
| Reporting and Compliance | Read projections, operational/financial/regulatory reports and filing evidence | Read-optimized; stale data is disclosed |

### 3.3 Key technology choices

| Concern | Choice | Rationale and trade-off |
|---|---|---|
| Runtime | FastAPI async services on Azure Container Apps | Fast delivery, OpenAPI, stateless scaling; requires disciplined async I/O and service boundaries |
| Transactional store | Azure Database for PostgreSQL Flexible Server, zone redundant | ACID transactions for claim, policy, authority, and payment records; less flexible global write scale than NoSQL |
| Evidence/projections | Cosmos DB SQL API, session consistency | Scales audit/projection workloads and provides change feed; cross-document transactions are limited to a partition |
| Documents | Azure Blob Storage with immutable policy/versioning | Economical large-object retention and legal hold; metadata consistency is maintained in PostgreSQL/Cosmos |
| Messaging | Azure Service Bus Premium topics/queues | Ordered sessions, duplicate detection, DLQ and managed enterprise messaging; throughput cost is higher than a basic queue |
| Cache | Azure Cache for Redis | Reduces repeated policy/reference reads; never stores authoritative medical or payment decisions |
| Identity | Microsoft Entra ID + app roles | Enterprise SSO, conditional access, lifecycle integration; external claimant federation needs separate validation |
| IaC/CI | Terraform and GitHub Actions with OIDC | Repeatable environments and no long-lived cloud secrets; requires state protection and pipeline governance |

### 3.4 Key decisions

| Decision | Choice | ADR |
|---|---|---|
| Domain decomposition | Claims, policy, finance, records, workflow, reporting bounded modules | ADR-001 |
| Transactional consistency | PostgreSQL per service schema with ACID local transactions | ADR-002 |
| Async reliability | Service Bus with outbox/inbox and DLQ | ADR-003 |
| Sensitive evidence | Blob immutable storage plus Cosmos audit projection | ADR-004 |
| Identity and authorization | Entra ID, app roles, policy-based authorization | ADR-005 |
| Runtime | Container Apps for stateless APIs and Functions for workers | ADR-006 |

## 4. Domain Modules and State

| Module | Core capabilities | Primary BRD coverage |
|---|---|---|
| Party and Employer | Party lifecycle, employer classifications, provider credentials, adjuster qualification | BR-1.x |
| Policy and Coverage | Policy versions, endorsements, coverage match, payroll and premium references | BR-2.x |
| Claims Lifecycle | FNOL, duplicate detection, assignment, investigation, evaluation, closure | BR-3.x, BR-4.x |
| Benefits and Payments | Benefits, reserves, approvals, payment intents, settlement, reconciliation | BR-5.x |
| Records and Communications | Evidence, document versions, communications, legal hold, audit | BR-6.x |
| Workflow and Rules | Work queues, deadlines, escalation, authority and jurisdiction configuration | BR-3.2, BR-5.2, BR-8.1 |
| Reporting and Compliance | Projections, reports, regulatory filing evidence and exports | BR-7.x |
| Administration and Access | Users, roles, organization scope, reference data, configuration audit | BR-8.1 |

### 4.1 Claim state machine

`Reported → Acknowledged → Assigned → Investigation Open → Evaluation Ready → Accepted | Denied | Further Review → Ongoing Benefits | Disputed → Resolved/Settled → Closed`.

Transitions are command-authorized, optimistic-concurrency checked, and recorded with actor, reason, timestamp, prior state, new state, and evidence references. Closure requires zero unresolved mandatory obligations, financial reconciliation, required documents, and an authorized approver. Legal hold blocks disposition and may block closure depending on configuration.

### 4.2 Runtime flow: FNOL through payment

```mermaid
sequenceDiagram
    participant U as Authorized User
    participant A as API Management
    participant C as Claims Service
    participant P as Policy Service
    participant W as Workflow Service
    participant R as Records Service
    participant B as Service Bus
    participant F as Finance Service
    U->>A: Submit FNOL
    A->>C: Validate and create claim
    C->>P: Match policy by employer and incident date
    P-->>C: Candidate coverage and conflicts
    C->>R: Store FNOL and evidence metadata
    C-->>B: ClaimReported event
    B->>W: Create assignment work item
    W-->>C: Assignment command
    C-->>U: Claim identifier and status
    C->>R: Record acknowledgment activity
    C-->>B: EvaluationAccepted event
    B->>F: Create reserve and payment work item
    F->>F: Enforce authority and idempotency
    F-->>B: PaymentStatusChanged event
    B->>R: Append financial audit event
```

## 5. Data Design

### 5.1 Transactional model

PostgreSQL is divided into schemas owned by the bounded modules: `party`, `policy`, `claims`, `finance`, and `admin`. Services may read another module only through a versioned API or replicated projection. UUIDv7 identifiers, UTC timestamps, soft deletion, `version` optimistic-concurrency columns, and `created_by`/`updated_by` fields are mandatory. Monetary amounts use `numeric(19,4)` with ISO currency; no floating-point money values are permitted.

| Aggregate | Key fields | Constraints and indexes |
|---|---|---|
| Employer/Party | party_id, tenant_id, type, legal_name, status | Unique `(tenant_id, normalized_legal_name)`; GIN search index for approved searchable attributes |
| Policy | policy_id, employer_id, policy_number, effective dates, jurisdiction | Unique `(tenant_id, policy_number, version)`; index `(employer_id, effective_from, effective_to)` |
| Claim | claim_id, tenant_id, employer_id, claimant_id, incident_at, status, policy_id | Index `(tenant_id, status, assigned_to)` and `(tenant_id, incident_at)`; unique external FNOL idempotency key |
| Investigation | investigation_id, claim_id, activity_type, occurred_at | Index `(claim_id, occurred_at desc)` |
| Benefit/Reserve | benefit_id/reserve_id, claim_id, category, amount, status | Index `(claim_id, status)`; append-only reserve history |
| Payment | payment_id, claim_id, idempotency_key, payee, amount, status | Unique `(tenant_id, idempotency_key)`; index `(status, next_action_at)` |
| Workflow item | work_item_id, claim_id, queue, assignee, due_at, state | Index `(queue, state, due_at)`; lease/version for competing workers |

### 5.2 Cosmos DB design

Cosmos stores audit events, reporting projections, regulatory filing snapshots, and integration processing records. Partition key is `/tenantId` for the initial single-tenant deployment with a planned hierarchical key `/tenantId,/aggregateId` when any tenant partition exceeds 20 GB. Session consistency is selected: a user sees its own writes while asynchronous reports may lag by up to five minutes.

- Audit container: partition `/tenantId`, TTL disabled by default, immutable application policy, analytical store disabled, query indexes on `aggregateType`, `aggregateId`, `occurredAt`, `actorId`; exclude large `before`/`after` blobs from indexes.
- Projection container: partition `/tenantId`, TTL 30 days for transient integration projections and seven years for report facts; composite indexes on `(status, occurredAt)` and `(jurisdiction, status)`.
- Integration inbox: partition `/tenantId`, unique key `/messageId`, TTL 30 days after completion; duplicate detection is enforced in both Service Bus and the inbox.
- Baseline capacity: 4,000 RU/s autoscale per production account, max 20,000 RU/s, with alert at 70% normalized RU and partition hotness over 2x median.

### 5.3 Documents and retention

Blob containers are separated by classification: `claim-evidence`, `medical-restricted`, `financial`, and `regulatory`. Private endpoints, customer-managed encryption keys, versioning, soft delete, and immutable retention policies are enabled. Malware scanning occurs before a document becomes available to users. Metadata includes tenant, aggregate, classification, source, authorization status, hash, version, and retention/legal-hold state. Seven-year baseline business retention and ten-year audit retention are assumptions A-06; legal/compliance configuration overrides them.

### 5.4 Audit event contract

```json
{
  "eventId": "uuidv7",
  "tenantId": "tenant-001",
  "occurredAt": "2026-12-17T12:00:00Z",
  "actor": {"subjectId": "entra-subject", "role": "adjuster"},
  "action": "ClaimEvaluationRecorded",
  "aggregate": {"type": "claim", "id": "claim-id", "version": 8},
  "classification": "restricted",
  "reason": "Coverage evidence reviewed",
  "correlationId": "uuid",
  "dataHash": "sha256"
}
```

## 6. APIs, Events, and Integrations

### 6.1 REST API conventions

All APIs are `/api/v1`, JSON over HTTPS, OAuth2 bearer tokens, `Idempotency-Key` for commands, `If-Match` for updates, and W3C `traceparent`. Errors use RFC 9457 Problem Details with `type`, `title`, `status`, `code`, `detail`, `correlationId`, and field errors. Default page size is 50, maximum 200. API Management applies 120 requests/minute/user and 2,000 requests/minute/service quotas.

| Method/path | Purpose | Required roles | Success and key errors |
|---|---|---|---|
| POST `/api/v1/fnols` | Create FNOL and claim | employer, claimant, intake, adjuster | 202 with claim id; 400 validation, 409 duplicate |
| GET `/api/v1/claims/{claimId}` | Retrieve authorized claim view | role plus scope | 200; 403/404 |
| POST `/api/v1/claims/{claimId}/assignments` | Assign/reassign claim | supervisor, admin | 202; 409 stale version, 422 qualification |
| POST `/api/v1/claims/{claimId}/decisions` | Record evaluation decision | adjuster, supervisor | 202; 403 authority, 422 missing evidence |
| POST `/api/v1/claims/{claimId}/reserves` | Create/revise reserve | adjuster, finance, supervisor | 202; 403 authority |
| POST `/api/v1/payments` | Create idempotent payment intent | finance, authorized adjuster | 202; 409 duplicate, 422 validation |
| POST `/api/v1/documents/uploads` | Start signed upload | authorized scoped user | 201; 413 size, 415 type |
| GET `/api/v1/reports/{reportId}` | Retrieve report/projection | scoped reporting role | 200; 202 if generating |
| POST `/api/v1/regulatory-filings` | Generate and submit filing | compliance | 202; 422 reconciliation, 503 regulator |

### 6.2 Service Bus events

Events use CloudEvents 1.0, immutable event IDs, schema version, tenant ID, correlation ID, occurred time, and aggregate version. Producers write an outbox row in the same PostgreSQL transaction as the domain change; a publisher drains the outbox. Consumers persist inbox IDs before side effects and are idempotent.

| Event | Producer | Consumers | Delivery/ordering |
|---|---|---|---|
| ClaimReported.v1 | Claims | Workflow, reporting, notifications | at-least-once; session by claim |
| ClaimAssigned.v1 | Claims | Reporting, notifications | at-least-once |
| EvidenceReceived.v1 | Records | Claims, workflow, reporting | at-least-once |
| EvaluationDecisionRecorded.v1 | Claims | Finance, reporting, compliance | ordered per claim |
| ReserveChanged.v1 | Finance | Reporting, audit | ordered per claim |
| PaymentStatusChanged.v1 | Finance | Claims, reporting, audit, notifications | ordered per payment |
| RegulatoryFilingSubmitted.v1 | Compliance | Audit, reporting | at-least-once |

Retry schedule is 10 seconds, 1 minute, 5 minutes, 15 minutes, then DLQ after five attempts. Poison messages are quarantined with operator replay requiring a new correlation ID and retained original event ID.

### 6.3 External integration controls

| Integration | Protocol/auth | Timeout/retry | Fallback |
|---|---|---|---|
| Policy source | REST or managed file adapter, mTLS/OAuth2 | 3 seconds connect, 10 seconds total; 3 exponential retries | Mark coverage pending; do not assert confirmed coverage |
| Medical providers | REST/webhook or secure file adapter, mTLS/OAuth2 | 10 seconds; 3 retries, DLQ | Queue evidence and show request pending |
| Finance/payment | REST, mTLS/OAuth2, idempotency key | 5 seconds; 3 retries only before accepted response | Keep payment intent pending; reconciliation queue |
| Identity | Entra OIDC/JWKS | 2-second token validation; cached keys 24 hours | Deny access if token cannot be validated |
| Notifications | REST, managed identity/API credential | 5 seconds; 4 retries | Persist notification pending/failure |
| Regulator | REST/SFTP adapter, certificate or OAuth2 | 30 seconds; 3 retries | Preserve filing package and route to compliance queue |

## 7. Security, Privacy, and Compliance

### 7.1 Identity and authorization

Entra ID authenticates workforce users with phishing-resistant MFA/conditional access. API Management validates issuer, audience, signature, expiry, scopes, and tenant. FastAPI authorization combines application roles with resource scope: organization, assigned claim, team, or compliance-wide. Medical records require an additional `medical:read` permission and recorded authorization basis. Finance actions require separation between preparer and approver for configurable thresholds. Privileged administration uses just-in-time access and produces audit events.

### 7.2 Protection controls

- TLS 1.2+ externally and private link/mTLS for service-to-service and external regulated integrations.
- AES-256 at rest; customer-managed keys in Key Vault for PostgreSQL, Cosmos, and Blob where supported.
- PII/medical values are masked in logs and excluded from traces. Search indexes contain tokenized or approved minimal fields only.
- Secrets are never stored in code or pipeline variables; managed identities and Key Vault references are mandatory.
- WAF rules, rate limits, payload size limits (document 100 MB, API 2 MB), malware scanning, and content-type allowlists protect ingestion.
- Audit records are append-only, hash-chained by tenant/day, replicated, and exported to immutable Blob retention storage.
- Quarterly access reviews, daily privileged-access review, and automated deprovisioning on Entra disablement.

### 7.3 Compliance implementation

Jurisdiction configuration contains effective dates, deadlines, forms, benefit formulas, licensing rules, reporting definitions, and approval owner. A rule change creates a new version and never mutates historical decisions. Regulatory reports include source snapshot, data version, preparer, approver, submission status, acknowledgment, correction history, and hash. Legal hold blocks deletion and disposition; exports are watermarked and access logged.

## 8. Non-Functional Requirements

| NFR | Target | Design mechanism and verification |
|---|---|---|
| Performance | Core API p95 <300 ms, p99 <750 ms at 75 peak RPS excluding third-party latency | Async FastAPI, indexed queries, Redis reference cache, load test at 2x peak |
| Throughput | 25 sustained/75 peak API RPS; 100 Service Bus messages/sec | Container Apps scale-out, partitioned queues, performance test for 30 minutes |
| Availability | 99.95% monthly core API; 99.9% reports | Multi-replica zones, managed database HA, health probes; monthly SLO calculation |
| Durability | 99.999999999% Blob target; PostgreSQL PITR | Zone redundancy, geo-backup, immutable copies; quarterly restore test |
| Recovery | RPO ≤15 min, RTO ≤60 min | Continuous backup, IaC rebuild, runbook exercise twice/year |
| Security | 100% API calls authenticated except documented public intake route; 0 critical vulnerabilities at release | Entra, SAST/DAST, dependency scan, penetration test, deny-by-default |
| Audit | 100% material mutations and privileged reads logged; audit query p95 <2 sec for 30-day range | Outbox/audit interceptor, Cosmos indexes, immutable archive verification |
| Data freshness | Operational projections ≤60 sec p95; regulatory extracts use explicit source snapshot | Service Bus lag monitoring and report metadata |
| Accessibility | WCAG 2.2 AA for supported web workflows | Automated axe checks plus manual keyboard/screen-reader assessment |
| Cost | Baseline Azure production budget ≤$18,000/month excluding external system fees | Autoscale caps, reserved capacity review, monthly cost dashboard |

## 9. Deployment, Resilience, and Operations

### 9.1 Environment topology

```mermaid
flowchart TD
    subgraph azure["Azure Subscription"]
        subgraph edge["Edge and Identity"]
            fd["Azure Front Door"]
            apim["API Management"]
            entra["Microsoft Entra ID"]
        end
        subgraph runtime["Runtime"]
            ca["Azure Container Apps"]
            func["Azure Functions Workers"]
        end
        subgraph services["Managed Services"]
            pg[/"(#quot;#quot;Azure Database for PostgreSQL Flexible Server#quot;#quot;)"/]
            cosmos[/"(#quot;#quot;Azure Cosmos DB#quot;#quot;)"/]
            blob[/"(#quot;#quot;Storage Account Blob#quot;#quot;)"/]
            sb[/"(#quot;#quot;Service Bus Premium#quot;#quot;)"/]
            kv[/"(#quot;#quot;Key Vault#quot;#quot;)"/]
            mon[/"(#quot;#quot;Azure Monitor and Application Insights#quot;#quot;)"/]
        end
    end
    users(("Authorized Users"))
    ext(("External Systems"))
    users --> fd
    fd --> apim
    apim --> entra
    apim --> ca
    ca --> pg
    ca --> cosmos
    ca --> blob
    ca --> sb
    func --> sb
    func --> cosmos
    ca --> kv
    func --> kv
    ca --> mon
    func --> mon
    ca --> ext
```

Production runs across three availability zones where supported. Container Apps use minimum two replicas per critical service, max 20 replicas, and revision-based blue/green deployment. Development, test, staging, and production have separate subscriptions/resource groups and data. Production data is never copied to lower environments; synthetic or masked fixtures are used.

### 9.2 Delivery controls

GitHub Actions uses workload identity federation and Terraform plan/apply gates. Pull requests require architecture/security review for schema, permission, event, and integration changes. Pipeline stages are lint/type-check, unit tests, contract tests, SAST, dependency/license scan, container scan, integration tests, migration validation, DAST, performance smoke, approval, deployment, and smoke verification. Database migrations are backward-compatible expand/contract migrations. Rollback redeploys the prior immutable image; destructive migrations require a separate approved change.

### 9.3 Resilience and failure handling

| Failure | Detection | Response | Data guarantee |
|---|---|---|---|
| Service instance loss | health probe, 5xx rate | Container Apps replaces replica; Front Door routes healthy traffic | committed PostgreSQL transaction retained |
| PostgreSQL zone failure | Azure HA alert | managed failover; circuit breaker returns retryable 503 during failover | RPO ≤15 min baseline |
| Service Bus outage | send failure/queue age | persist outbox; replay when broker recovers | no acknowledged domain event is lost |
| External payment outage | timeout/error ratio | payment remains `PendingExternal`; retry and reconcile, never duplicate due to idempotency | financial intent retained |
| Cosmos throttling | 429/RU alert | SDK retry with jitter, autoscale, hot-partition remediation | source transaction remains authoritative |
| Blob upload failure | checksum/scan failure | quarantine object, allow retry, keep metadata pending | no unsafe document exposure |
| Unauthorized access attempt | Entra/APIM/app denial | deny, alert on threshold, audit event | no data returned |
| Poison message | five failed deliveries | DLQ, operator triage and replay | original event and attempts retained |

Backups: PostgreSQL PITR 35 days plus weekly full backup retained 12 weeks; Cosmos continuous backup; Blob geo-redundant storage and immutable archive. Twice-yearly disaster recovery exercises demonstrate RTO/RPO and restore audit evidence.

### 9.4 Operational ownership

Claims operations owns business queue exceptions; finance owns payment reconciliation; compliance owns regulatory filings and retention policy; security owns access reviews and incidents; platform engineering owns availability, deployment, backups, and cost. Severity 1 incidents page on-call immediately, target acknowledgment is 5 minutes, mitigation 30 minutes, and post-incident review within five business days.

## 10. Observability

| Signal | What is measured | Tool | SLI/SLO or threshold | Alert and action |
|---|---|---|---|---|
| API metrics | Request rate, p50/p95/p99 latency, 4xx/5xx, saturation | OpenTelemetry + Application Insights/Azure Monitor | p95 <300 ms; availability 99.95% | Page at 5-minute 5xx >2% or p99 >750 ms |
| Queue metrics | Active messages, oldest age, dead-letter count, publish failures | Azure Monitor Service Bus | oldest message <60 sec p95; DLQ = 0 untriaged | Page at age >5 min; ticket on any DLQ |
| Database metrics | CPU, connections, lock waits, storage, slow queries, Cosmos RU/429 | Azure Monitor | PostgreSQL CPU <70%; Cosmos 429 <0.1% | Scale/tune at 70%; page on sustained 429 >1% |
| Business metrics | FNOL creation, assignment age, evaluation age, payment pending age, closure backlog | Application Insights custom metrics | assignment work item p95 <15 min; pending payment p95 <4 hours | Operations escalation when threshold breached |
| Audit metrics | Audit write success, archive lag, hash-chain verification | Application Insights + scheduled verifier | 100% material event coverage; archive lag <15 min | Page on write failure or verification mismatch |
| Logs | Structured events with correlation, actor, resource, outcome; PII masked | Azure Monitor Logs | 30-day hot retention, 10-year restricted archive | Alert on auth-denial burst or policy violation |
| Traces | End-to-end API-to-service-to-integration spans | OpenTelemetry/Application Insights | 99% sampled for errors, 10% baseline | Trace error spikes to dependency/runbook |

Dashboards include executive SLO, claims operations, finance reconciliation, compliance filing, security/access, and platform health views. Every alert links to a runbook for queue replay, payment reconciliation, access investigation, restore, or filing correction.

## 11. Scalability and Capacity

| Component | Scaling dimension | Strategy | Trigger and limits | Bottleneck and mitigation |
|---|---|---|---|---|
| Front Door/APIM | requests and concurrent users | managed scale and quotas | 75 peak RPS baseline; throttle at 2,000 RPS/service | quota protects downstream; add gateway units at 70% capacity |
| Container Apps APIs | CPU, memory, HTTP concurrency | horizontal replicas | CPU >70% or concurrency >60 for 5 min; min 2/max 20 | slow external calls isolated behind async commands |
| Function workers | queue depth | KEDA/event scale | oldest message >60 sec or >100 active; min 1/max 30 | partition queues by workload and use DLQ |
| PostgreSQL | transactions, storage | zone HA, read replicas for reports, query/index tuning | CPU >70%, connections >70%, storage >70%; 2 TB initial limit | partition large audit/query tables; reporting uses Cosmos |
| Cosmos DB | RU and partition size | autoscale and partition design | RU >70% or 429 >0.1%; 4k–20k RU/s; partition <20 GB target | hierarchical partition key and archive old projections |
| Blob Storage | object volume | automatic tiering | hot-to-cool after 30 days, archive after retention policy allows | lifecycle rules and immutable archive |
| Redis | cache operations | managed scale-out | memory >70% or hit rate <80%; 2–6 GB initial | bounded TTL and cache only reference data |
| Service Bus | events and ordering | Premium messaging units/topics | CPU >70% or queue age >60 sec; 1–4 messaging units | separate critical payment queue and bulk reporting queue |

Capacity baseline: 75 peak API RPS at 2,000 concurrent users, approximately 6.5 million API requests/day at 25% peak-hour concentration, 100 messages/sec burst, 2 million claims over seven years, and 250 GB/year documents. Load tests must sustain 150 RPS for 30 minutes with p95 under 300 ms for internal operations, while external dependency latency is measured separately.

## 12. Requirements Traceability

| Requirement set | Design coverage |
|---|---|
| BR-1.1.1–BR-1.1.4 | Party and Employer module; PostgreSQL party schema; role-scoped APIs; §4, §5, §6, §7 |
| BR-2.1.1–BR-2.1.4 | Policy module, effective-dated versions, coverage-match adapter; §4, §5, §6 |
| BR-3.1.1–BR-3.2.3 | FNOL API, ClaimReported event, workflow assignment, acknowledgment audit; §4, §6 |
| BR-4.1.1–BR-4.2.2 | Investigation aggregate, restricted medical documents, decision event, state machine; §4, §5, §7 |
| BR-5.1.1–BR-5.2.2 | Finance module, reserve/payment APIs, idempotency, authority and reconciliation; §5, §6, §9 |
| BR-6.1.1–BR-6.1.3 | Blob classification, document metadata, immutable audit, legal hold; §5, §7, §10 |
| BR-7.1.1–BR-7.2.2 | Cosmos projections, reporting APIs, filing snapshots and regulator adapter; §5, §6, §7 |
| BR-8.1.1–BR-8.1.4 | Entra roles, admin controls, workflow escalation, observability and operations; §7, §10 |
| NFR-PERF-01 | p95/p99 targets, caching, scaling and load tests; §8, §11 |
| NFR-SEC-01 | Entra, least privilege, MFA, encryption, Key Vault, WAF, masking; §7 |
| NFR-AVAIL-01 | 99.95% SLO, zones, HA, backup, RTO/RPO; §8, §9, §10 |
| NFR-COMP-01 | Versioned jurisdiction rules and filing evidence; §7 |
| NFR-UX-01 | React responsive UI and WCAG 2.2 AA; §8 |
| NFR-AUD-01 | Audit event contract, hash chain, immutable archive; §5, §7, §10 |
| NFR-DATA-01 | ownership, validation, versioning, retention, legal hold; §5, §7 |

## 13. Module Dependencies

| Module | Responsibility | Internal dependencies | External dependencies | Type | Failure impact and fallback |
|---|---|---|---|---|---|
| Party and Policy | Party, employer, provider, policy and coverage | Administration; Claims read API | Policy source, PostgreSQL, Redis | REST/data | Coverage marked pending; cached reference data for 5 minutes |
| Claims Lifecycle | FNOL, assignment, investigation, evaluation, closure | Party/Policy; Records; Workflow | PostgreSQL, Service Bus, medical adapter | REST/event/data | Accept intake and queue; no unsupported decision |
| Benefits and Payments | Benefits, reserves, authority, payments, settlement | Claims; Records | Finance system, PostgreSQL, Service Bus | REST/event/data | Payment intent pending and reconciled later |
| Records and Audit | Documents, communications, audit, legal hold | Administration | Blob, Cosmos, malware scanner, Key Vault | data/event | Quarantine upload; audit write failure blocks material mutation |
| Workflow and Rules | Work items, deadlines, escalation, rules | Claims; Administration | Service Bus, Cosmos configuration | event/REST/data | DLQ and operations escalation; no silent expiry |
| Reporting and Compliance | Projections, operational reports, filings | All domain event streams | Cosmos, regulator adapter, Blob | event/REST/data | Report marked stale; filing package retained for retry |
| Administration and Access | Users, roles, configuration | None | Entra ID, Key Vault | REST/library | Deny access on identity uncertainty; historical actions retained |
| API Gateway | Routing, auth validation, throttling | All APIs | Front Door, Entra ID | REST | Reject invalid traffic; protect services |

```mermaid
flowchart LR
    subgraph api["API Layer"]
        gateway["Claims API"]
        reportingApi["Reporting API"]
    end
    subgraph domain["Domain Modules"]
        party["Party and Policy"]
        claims["Claims Lifecycle"]
        finance["Benefits and Payments"]
        records["Documents and Audit"]
        workflow["Workflow and Rules"]
        reports["Reporting and Compliance"]
    end
    subgraph infra["Infrastructure"]
        pg[/"(#quot;#quot;PostgreSQL#quot;#quot;)"/]
        cosmos[/"(#quot;#quot;Cosmos DB#quot;#quot;)"/]
        blob[/"(#quot;#quot;Blob Storage#quot;#quot;)"/]
        bus[/"(#quot;#quot;Service Bus#quot;#quot;)"/]
        redis[/"(#quot;#quot;Redis#quot;#quot;)"/]
    end
    policyExt(("Policy Source"))
    payExt(("Payment System"))
    regulator(("Regulator"))
    gateway -->|"REST"| claims
    gateway -->|"REST"| party
    reportingApi -->|"REST"| reports
    claims -->|"REST"| party
    claims -->|"data"| pg
    party -->|"data"| pg
    finance -->|"data"| pg
    records -->|"data"| blob
    records -->|"data"| cosmos
    reports -->|"data"| cosmos
    claims -.->|"event"| bus
    finance -.->|"event"| bus
    bus -.->|"event"| workflow
    workflow -->|"REST"| claims
    party -->|"REST"| policyExt
    finance -->|"REST"| payExt
    reports -->|"REST"| regulator
    party -->|"cache"| redis
```

The graph is acyclic at the synchronous dependency level. Claims-to-workflow-to-claims interaction is command/event based and broken by Service Bus, outbox, and inbox boundaries; no service directly calls back synchronously through the same path.

## 14. Architecture Decision Records

### ADR-001: Bounded modules instead of a shared monolith
- **Status:** Accepted
- **Date:** 2026-12-17
- **Context:** BR-1.x through BR-8.x span distinct ownership, risk, and scaling characteristics; regulated changes must be isolated.
- **Decision:** Deploy independently scalable modules around Party/Policy, Claims, Finance, Records, Workflow, Reporting, and Administration, with APIs/events between them.
- **Options considered:** Shared monolith — simpler deployment but larger blast radius and weaker ownership; microservices/modules — operational overhead but independent controls and scaling.
- **Consequences:** More deployment and contract-testing complexity; supports regulated separation and future teams.
- **Related:** §3, §4, §13.

### ADR-002: PostgreSQL for authoritative transactional records
- **Status:** Accepted
- **Date:** 2026-12-17
- **Context:** Claims, coverage, authority, reserves, and payments require ACID transactions, constraints, and effective-dated relationships.
- **Decision:** Use Azure Database for PostgreSQL with schema ownership per module and no shared table writes.
- **Options considered:** Cosmos DB only — elastic scale but weaker relational constraints; PostgreSQL — strong consistency and financial integrity with vertical/replica scaling.
- **Consequences:** Cross-module transactions are avoided; reporting projections add eventual consistency; operational SQL expertise is required.
- **Related:** §5, §8, ADR-004.

### ADR-003: Service Bus with transactional outbox/inbox
- **Status:** Accepted
- **Date:** 2026-12-17
- **Context:** FNOL, assignment, audit, payment status, and regulatory workflows need reliable asynchronous processing without lost or duplicated side effects.
- **Decision:** Use Service Bus Premium, CloudEvents, PostgreSQL outbox, consumer inbox, duplicate detection, retries, and DLQ.
- **Options considered:** Direct synchronous calls — simpler but couples availability and causes timeout cascades; Event Hubs — high-throughput stream but less suitable for commands/DLQ; Service Bus — durable enterprise commands and subscriptions at higher cost.
- **Consequences:** At-least-once delivery requires idempotent handlers and operational replay procedures.
- **Related:** §6, §9, §10.

### ADR-004: Separate document, audit, and reporting stores
- **Status:** Accepted
- **Date:** 2026-12-17
- **Context:** Medical documents, immutable audit evidence, and analytical reports have different access, retention, indexing, and volume characteristics.
- **Decision:** Store large files in Blob, audit/projection records in Cosmos, and business transactions in PostgreSQL.
- **Options considered:** All PostgreSQL — simpler joins but higher storage/indexing cost and weaker immutable-object controls; all Cosmos — flexible scale but weaker financial relational semantics; polyglot persistence — tailored controls with operational complexity.
- **Consequences:** Metadata reconciliation and retention coordination are required; classification boundaries are explicit.
- **Related:** §5, §7, §10.

### ADR-005: Entra ID with policy-based least privilege
- **Status:** Accepted
- **Date:** 2026-12-17
- **Context:** BR-6.x, BR-8.x, COMP-03, and NFR-SEC-01 require strong identity, scoped access, medical restrictions, and deprovisioning.
- **Decision:** Use Entra OIDC, MFA/conditional access, app roles, resource authorization, JIT privileged access, and quarterly reviews.
- **Options considered:** Custom identity — maximum control but unacceptable security/operations burden; Entra — enterprise controls and lifecycle integration with provider dependency.
- **Consequences:** External claimant federation and regulator access need separately approved trust models.
- **Related:** §7, §8, §10.

### ADR-006: Container Apps for APIs and Functions for workers
- **Status:** Accepted
- **Date:** 2026-12-17
- **Context:** NFR-PERF-01 and NFR-AVAIL-01 require stateless HTTP scaling, while queue consumers need event-driven scale-to-work.
- **Decision:** Run FastAPI containers on Azure Container Apps and queue/event workers on Azure Functions with managed identity.
- **Options considered:** AKS — more control but higher platform burden; App Service — simpler HTTP hosting but less natural queue scaling; Container Apps/Functions — managed scale and lower operations overhead.
- **Consequences:** Platform limits and cold starts must be load-tested; high-throughput future needs may justify AKS.
- **Related:** §3, §9, §11.

### ADR-007: Configurable effective-dated jurisdiction rules
- **Status:** Accepted
- **Date:** 2026-12-17
- **Context:** OQ-01/OQ-04 identify variation in deadlines, benefits, forms, licensing, and reporting; hard-coded rules would make compliance changes unsafe.
- **Decision:** Store versioned jurisdiction rules with compliance approval, effective dates, simulation/validation, and historical decision references.
- **Options considered:** Hard-coded rules — fast initially but unsafe to update; external rules engine — powerful but introduces cost/vendor dependency; versioned application configuration — traceable and manageable baseline.
- **Consequences:** Governance and rule testing are mandatory; legal interpretation remains outside the system.
- **Related:** §4.1, §7.3, §12.

### ADR-008: Single primary region with paired-region recovery baseline
- **Status:** Accepted
- **Date:** 2026-12-17
- **Context:** No jurisdiction or budget mandate for active-active deployment was supplied; A-03 and NFR-AVAIL-01 require quantified recovery.
- **Decision:** Use zone-redundant primary services, geo-backups, immutable archives, RPO ≤15 minutes, and RTO ≤60 minutes; evaluate active-active after jurisdiction and cost validation.
- **Options considered:** Active-active multi-region — lower regional outage impact but higher data residency and conflict complexity; single region with paired recovery — lower cost and simpler consistency with controlled outage recovery.
- **Consequences:** A regional outage causes planned service interruption within RTO; DR exercises are mandatory.
- **Related:** §8, §9, §11.

## 15. Risks, Constraints, and Delivery Gates

| Risk/constraint | Impact | Mitigation and gate |
|---|---|---|
| Jurisdictions and statutory rules unresolved | Incorrect benefits, deadlines, filings, licensing | Compliance signs off initial jurisdiction matrix and effective-dated rules before production |
| External systems unnamed | Integration schedule and data correctness risk | Interface inventory, contract tests, sandbox certification before end-to-end readiness |
| Legacy source unknown | History loss or duplicate records | Resolve OQ-17; if present, execute profiling, reconciliation, dry-run, and rollback plan |
| Medical authorization unclear | Privacy breach or unusable evidence | Privacy/legal approve authorization matrix and disclosure audit before medical integration |
| Payment authority thresholds unclear | Unauthorized money movement | Finance and claims leadership approve authority matrix and segregation tests |
| Reporting projections eventually consistent | Stale operational/regulatory data | Display freshness watermark; regulatory filing uses locked source snapshot |
| Cost ceiling exceeded | Budget risk | Monthly cost review, autoscale caps, reserved-capacity decision at 90-day baseline |

Production go-live gates: jurisdiction and privacy approval; threat model and penetration test; 100% critical API contract tests; payment idempotency/reconciliation test; audit hash/restore verification; DR exercise meeting RPO/RTO; WCAG assessment; load test at 2x peak; and compliance filing sandbox acceptance.

## 16. Glossary

| Term | Meaning |
|---|---|
| FNOL | First Notice of Loss, the initial report of a workplace injury or illness |
| Adjuster | Claims representative responsible for investigation and handling |
| Reserve | Financial estimate recorded for expected claim obligations |
| Legal hold | Preservation instruction that suspends normal disposition |
| TPA | Third-party administrator handling claims or administrative services |
| Claim file | Complete evidence, activity, decision, communication, and financial record for a claim |
| SLO | Service-level objective measured against an operational target |

## 17. References and Source Traceability

1. Upstream `BA-dynamic-agent/BRD.md`, version 1.0, 2026-12-17; requirements BR-1.1.1 through BR-8.1.4, NFR-PERF-01 through NFR-DATA-01, COMP-01 through COMP-05, OQ-01 through OQ-18.
2. User request: end-to-end SDLC for a Workers' Compensation Insurance Management web application.
3. Knowledge-base retrieval: Workers Compensation Insurance Claims Management — FNOL, assignment, investigation, payment, audit, medical privacy, and Azure architecture guidance.
4. Azure managed-service defaults supplied by the Architect role: Azure, FastAPI, PostgreSQL/Cosmos DB, Service Bus, Terraform, GitHub Actions, OpenTelemetry/Azure Monitor, Entra ID/Key Vault/RBAC.
