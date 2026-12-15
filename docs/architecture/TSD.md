# Technical Specification Document — Property & Casualty Insurance Broker Portal

**Date:** 2026-12-15  
**Version:** 1.0  
**Status:** Draft for implementation planning  
**Mode:** DEEP

## Document Approach

### Project profile
- Transactional, broker-facing web portal with API-first microservices and workflow orchestration.
- Five connected capabilities: customer submissions, quote generation, coverage comparison, policy binding, and FNOL claim intake (BR-1.1–BR-5.6).
- Sensitive customer, policy, and claim data requiring strong identity, authorization, encryption, immutable auditability, and privacy controls (NFR-SEC-01, NFR-SEC-02, NFR-AUD-01, NFR-COMP-01).
- External carrier rating, policy-administration, and claims-intake boundaries are assumed because the BRD identifies those outcomes without naming systems (ASM-03, DEP-02–DEP-04).
- Azure managed services are selected as defaults because no technology stack was provided; synchronous REST is paired with asynchronous Service Bus processing for long-running external interactions.

### Mode and technology stack
DEEP is selected because this is a regulated insurance workflow with money/coverage decisions, five bounded capabilities, multiple external integrations, and material audit and availability concerns.

| Concern | Choice | Basis and trade-off |
|---|---|---|
| Web/API | React SPA, FastAPI async BFF, Azure API Management | API-first and broker UX; BFF reduces frontend coupling. |
| Runtime | Azure Container Apps with managed identity | Lower operational overhead than AKS; sufficient autoscaling for portal workloads. |
| Transactional data | Azure Database for PostgreSQL Flexible Server | ACID relationships and workflow integrity; less flexible global writes than Cosmos DB. |
| Workflow/audit | Azure Cosmos DB NoSQL | High-volume append-oriented status/audit records; partitioned by tenant and aggregate. |
| Documents | Azure Blob Storage | Durable object storage with private endpoints and lifecycle policies. |
| Messaging | Azure Service Bus Premium | Commands/events, retries, DLQ, duplicate detection, and ordered sessions. |
| Cache | Azure Cache for Redis | Short-lived reference-data and read caching; never authoritative for policy decisions. |
| Identity | Microsoft Entra ID | OIDC/OAuth2, tenant-aware identities, app roles, and conditional access. |
| Observability | OpenTelemetry, Application Insights, Azure Monitor, Log Analytics | End-to-end traces and operational SLOs. |
| IaC/CI-CD | Terraform and GitHub Actions | Repeatable environments, policy checks, and controlled promotion. |

### Tailoring decisions

| Topic | Included / Omitted | Reason |
|---|---|---|
| Domain workflows and state models | Included | BRD defines multi-step submission, quote, bind, and FNOL lifecycles. |
| API and integration contracts | Included | Portal consumes and exposes synchronous and asynchronous boundaries. |
| Event and messaging design | Included | Quote, bind, FNOL and audit operations may be asynchronous; resilience requires durable commands. |
| Data and retention design | Included | PII, policy, claim and audit records are persisted. |
| Security and compliance | Included | NFR-SEC-01/02 and NFR-COMP-01 explicitly require controls. |
| Deployment, DR, observability, scalability | Included | NFR-AVAIL-01, NFR-PERF-01 and operational criticality. |
| Migration and cutover | Omitted | BRD specifies no legacy system or migration scope. |
| Payment processing | Omitted | Payment/premium handling is explicitly an open question (OQ-11), not implemented in this design. |
| Customer self-service | Omitted | BRD defines brokers as primary users (ASM-01). |

## 1. Purpose, Scope and Architectural Guardrails

### 1.1 Purpose
Provide brokers a single, traceable path from submission creation through quote evaluation and policy binding, then enable policy-context FNOL submission. The portal does not perform underwriting adjudication, claims adjustment, settlement, or carrier-system replacement.

### 1.2 Scope

**In scope:** broker authentication; tenant/agency authorization; submission draft and validation; quote orchestration and result normalization; side-by-side comparison; bind confirmation and policy record; FNOL draft and submission; document metadata and private evidence storage; statuses, notifications within the portal, audit, operational telemetry, and integration resilience.

**Out of scope:** carrier rating algorithms, underwriting policy rules, post-FNOL claims handling, endorsements/renewals/cancellations, customer independent self-service, carrier onboarding, jurisdiction-specific legal interpretation, payment collection, and migration.

### 1.3 Assumptions

- **A-01:** A broker belongs to one or more agencies/tenants; every business aggregate carries `tenant_id` and access is tenant-scoped.
- **A-02:** Carrier rating, policy administration, and claims intake expose REST or REST-compatible APIs and can return asynchronous status callbacks or polling results.
- **A-03:** Initial operational targets are 2,000 concurrent broker sessions, 50 quote requests/second peak, 20 bind requests/second peak, and 10 FNOL submissions/second peak; these are capacity baselines pending business confirmation of OQ-01/OQ-02.
- **A-04:** Audit records are retained for 7 years; business data for 7 years after policy/claim closure; uploaded evidence for 7 years after FNOL closure, subject to jurisdictional override.
- **A-05:** Initial deployment serves one primary Azure region with paired-region disaster recovery; active-active carrier integration is not assumed.
- **A-06:** No payment authorization is required before the portal records a bind request; payment requirements remain a future integration boundary.

### 1.4 Key decisions

| Decision | Choice | Link |
|---|---|---|
| Service boundaries | Separate submission, quote, comparison, binding, FNOL and audit modules behind a BFF | ADR-001 |
| Consistency boundary | PostgreSQL per-domain transactional store; Cosmos for audit/status projections | ADR-002 |
| Long-running operations | Service Bus commands with idempotency, retries and DLQ | ADR-003 |
| External integration isolation | Adapter contracts and circuit breakers per carrier/system | ADR-004 |
| Identity and access | Entra ID OIDC with tenant and role claims plus service-side authorization | ADR-005 |
| Runtime | Azure Container Apps with private networking and managed identity | ADR-006 |
| Evidence handling | Private Blob Storage with malware scanning and short-lived SAS | ADR-007 |
| Recovery posture | Zone-redundant primary services plus paired-region backups and warm deployment | ADR-008 |

## 2. System Architecture

### 2.1 Logical architecture

```mermaid
flowchart LR
    subgraph channel["Broker Experience"]
        web["Broker Portal SPA"]
        bff["Portal BFF"]
    end
    subgraph platform["Azure Application Platform"]
        gateway["API Management"]
        identity["Microsoft Entra ID"]
        submission["Submission Service"]
        quote["Quote Orchestration Service"]
        compare["Coverage Comparison Service"]
        bind["Policy Binding Service"]
        fnol["FNOL Service"]
        workflow["Workflow and Status Service"]
        docs["Document Service"]
        audit["Audit Service"]
        bus["Service Bus"]
    end
    subgraph data["Managed Data"]
        postgres[("Azure Database for PostgreSQL")]
        cosmos[("Azure Cosmos DB")]
        blob[("Azure Blob Storage")]
        redis[("Azure Cache for Redis")]
    end
    subgraph external["External Insurance Systems"]
        rating(("Carrier Rating Systems"))
        pas(("Carrier Policy Administration"))
        claims(("Claims Intake"))
    end
    web --> bff
    bff --> gateway
    gateway --> identity
    gateway --> submission
    gateway --> quote
    gateway --> compare
    gateway --> bind
    gateway --> fnol
    submission --> postgres
    quote --> postgres
    compare --> postgres
    bind --> postgres
    fnol --> postgres
    workflow --> cosmos
    docs --> blob
    audit --> cosmos
    submission --> bus
    quote --> bus
    bind --> bus
    fnol --> bus
    quote --> rating
    bind --> pas
    fnol --> claims
    gateway --> redis
```

### 2.2 Components

| Component | Responsibility | Consistency / failure behavior |
|---|---|---|
| Broker Portal SPA | Wizard screens, comparison grid, review/confirm screens, resumable drafts | No authoritative business state; retries via BFF. |
| Portal BFF | Session-aware aggregation, anti-overposting, response shaping | Stateless; timeout budget 2 seconds for synchronous calls. |
| Submission Service | Customer/risk/coverage submission CRUD and readiness validation | PostgreSQL transaction; optimistic versioning. |
| Quote Orchestration Service | Quote request lifecycle, carrier adapters, normalized quote results | Durable command; returns `202` while pending; idempotent by request key. |
| Comparison Service | Comparable-option projection and selection evidence | Read model; recomputes when quote changes. |
| Policy Binding Service | Eligibility recheck, bind confirmation, policy record | Transactional outbox plus idempotent carrier request. |
| FNOL Service | Policy-context loss intake and evidence metadata | Validates policy status; durable command and confirmation. |
| Workflow and Status Service | Cross-service status timeline and user-facing activity feed | Cosmos projection built from domain events. |
| Document Service | Virus scan, metadata, upload/download authorization | Blob private endpoints; quarantine until scan passes. |
| Audit Service | Append-only business audit events and access events | Cosmos append model, immutable retention policy. |
| Service Bus | Commands, events, retries, DLQ and duplicate detection | Premium tier, sessions for aggregate ordering. |
| External adapters | Carrier-specific contracts, auth, mapping and resilience | Isolated circuit breakers and dead-lettered failures. |

### 2.3 Architectural principles

1. Each service owns its tables and publishes integration events; no cross-service database joins.
2. Every write accepts an idempotency key and carries correlation/causation IDs.
3. External responses are normalized into stable portal contracts; carrier-specific fields remain in versioned extension payloads.
4. A quote or policy is never considered authoritative from cache or UI state; the owning service rechecks current state at selection and bind time.
5. Sensitive values are masked in logs and never placed in URLs.

## 3. Broker Workflows and State Models

### 3.1 End-to-end workflow

The broker creates and saves a submission, validates readiness, requests quotes, reviews normalized quote results, compares options, records a selection, confirms binding, views the resulting policy, and submits FNOL against the policy. Quote, bind, and FNOL operations use durable asynchronous commands when an external system is not immediately available. Every command carries a correlation ID, causation ID, tenant ID, aggregate ID, and idempotency key.

All external calls use a 3-second connect timeout and 10-second read timeout. Retries use exponential backoff of 1, 2, and 4 seconds, with a maximum of three attempts. A circuit breaker opens after 5 failures in 30 seconds. Pending work is visible to the broker through the workflow status projection.

### 3.2 Submission lifecycle

| State | Allowed next states | Entry condition |
|---|---|---|
| Draft | ReadyForQuote, Abandoned | Broker saves draft. |
| ReadyForQuote | QuoteRequested, Draft | Validation passes. |
| QuoteRequested | Quoting, QuoteFailed, Draft | Durable quote command accepted. |
| Quoting | Quoted, QuoteFailed, ManualReview | Carrier response or timeout. |
| Quoted | QuoteRequested, Bound, Expired | At least one selectable quote exists. |
| Bound | FNOLAvailable, Closed | Policy reference confirmed. |
| Expired | QuoteRequested, Closed | Validity window elapsed. |
| ManualReview | Quoted, QuoteFailed | Authorized operator resolves review. |
| Closed | none | Business record closed. |

Transitions are append-only events. Commands include an expected aggregate version; a mismatch returns `409 Conflict` with the current state.

### 3.3 Business rules

| Rule | Enforcement |
|---|---|
| Required fields must pass line-of-business validation | Submission Service before quote command. |
| A quote is selectable only when available, unexpired, and based on the current submission version | Quote Service and Binding Service recheck. |
| Comparison values carry a comparability class and source quote reference | Comparison Service mapping catalog. |
| A changed risk or requested coverage marks affected quotes stale | Submission change event consumed by Quote Service. |
| Binding requires explicit broker confirmation and a current terms hash | Binding Service stores confirmation and SHA-256 terms hash. |
| FNOL requires an active or claims-eligible policy | FNOL Service validates policy context. |

### 3.4 Error handling

| Error | API behavior | Recovery |
|---|---|---|
| Invalid or missing field | `422` with field errors | Broker corrects data. |
| Unauthorized resource | `403` without resource detail | Security event emitted. |
| Stale aggregate | `409` with current version | Refresh and review. |
| Repeated idempotent request | Return original result | Safe retry. |
| Same key with different payload | `409 IDEMPOTENCY_CONFLICT` | New key after correction. |
| External service unavailable | `202` pending or `503` if queue unavailable | Retry worker and visible status. |
| Business decline | Normal business result with reason code | Broker revises submission or selects another option. |
| Failed document scan | `422 DOCUMENT_REJECTED` | Upload a clean file. |

## 4. Interfaces, APIs and Integration Contracts

### 4.1 API conventions

- Base path: `/api/v1`; JSON over HTTPS; UTC ISO-8601 timestamps; UUID identifiers.
- OAuth2 bearer tokens from Microsoft Entra ID; scopes are `broker.portal`, `broker.submissions.write`, `broker.quotes.write`, `broker.bind.write`, and `broker.fnol.write`.
- Required headers: `Authorization`, `X-Correlation-Id`, `Idempotency-Key` on command POSTs, and `If-Match` on updates.
- Error shape: `{code, message, correlationId, fieldErrors[], retryable}` with no personal data in messages.
- Rate limits: 120 requests/minute per broker and 600 requests/minute per tenant, with a burst of 30; excess returns `429` and `Retry-After`.

### 4.2 Portal API contract

| Method and path | Purpose | Success | Main errors |
|---|---|---|---|
| `POST /submissions` | Create draft | `201 Submission` | `422`, `409` |
| `GET /submissions/{id}` | Retrieve authorized submission | `200 Submission` | `403`, `404` |
| `PATCH /submissions/{id}` | Update draft | `200 Submission` | `409`, `422` |
| `POST /submissions/{id}/validate` | Return readiness issues | `200 ValidationResult` | `403`, `404` |
| `POST /submissions/{id}/quote-requests` | Start quote generation | `202 QuoteRequest` | `409`, `422`, `429` |
| `GET /quote-requests/{id}` | Read quote status/results | `200 QuoteRequest` | `404` |
| `GET /submissions/{id}/comparisons` | Load comparison view | `200 ComparisonSet` | `404`, `409` |
| `POST /comparisons/{id}/selection` | Record selected option | `201 Selection` | `409`, `422` |
| `POST /bind-requests` | Confirm/start binding | `202 BindRequest` | `409`, `422`, `503` |
| `GET /policies/{id}` | View policy detail | `200 Policy` | `403`, `404` |
| `POST /policies/{id}/fnol` | Start FNOL draft | `201 FNOLDraft` | `403`, `422` |
| `PATCH /fnol/{id}` | Save FNOL draft | `200 FNOLDraft` | `409`, `422` |
| `POST /fnol/{id}/submit` | Submit FNOL | `202 FNOLSubmission` | `409`, `422`, `503` |
| `POST /documents/upload-sessions` | Issue upload session | `201 UploadSession` | `403`, `413` |

Maximum JSON request body is 1 MB, maximum document size is 25 MB, and maximum 20 documents attach to one aggregate. Payload schemas are versioned per line of business.

### 4.3 Messaging contract

| Entity | Message | Key | Consumer | Delivery |
|---|---|---|---|---|
| `submission.commands` | `QuoteRequested` | `submission_id` | Quote Orchestration | At-least-once, ordered by session. |
| `domain.events` | `SubmissionChanged`, `QuoteAvailable`, `QuoteExpired` | aggregate ID | Comparison, Workflow, Audit | At-least-once. |
| `bind.commands` | `BindRequested` | `quote_id` | Binding Service | Duplicate detection for 10 minutes. |
| `fnol.commands` | `FNOLSubmitted` | `fnol_id` | FNOL adapter | At-least-once. |
| `integration.events` | `CarrierStatusReceived` | external reference | Owning adapter | At-least-once. |
| `audit.events` | `BusinessActionRecorded` | event ID | Audit Service | Append-only. |

Every message contains `event_id`, `event_type`, `schema_version`, `occurred_at`, `tenant_id`, `aggregate_type`, `aggregate_id`, `correlation_id`, `causation_id`, `producer`, and `payload`. Consumers retain processed event IDs for 30 days. Poison messages move to a dead-letter queue after 10 deliveries.

### 4.4 External integrations

| Integration | Direction | Authentication | Contract and fallback |
|---|---|---|---|
| Carrier rating | Outbound quote request; inbound callback or polling result | mTLS/OAuth2 credentials held in Key Vault | Adapter maps carrier codes to canonical quote schema; timeout becomes pending. |
| Carrier policy administration | Outbound bind; inbound policy result | mTLS/OAuth2 with managed certificate rotation | Idempotency key and terms hash prevent duplicate binds; ambiguous results enter manual review. |
| Claims intake | Outbound FNOL; inbound claim reference | mTLS/OAuth2 | Accepted status is persisted before broker confirmation; retry through durable command. |
| Malware scanner | Private blob event to scanning service | Managed identity and private endpoint | File remains quarantined until clean result. |

## 5. Data Design

### 5.1 Ownership and relational model

PostgreSQL is the system of record for transactional aggregates. Each service owns a schema; services do not update another service's tables. The core relationships are `tenant -> broker -> customer -> submission -> quote -> coverage option -> bind request -> policy -> FNOL`. Cross-service references use immutable UUIDs and are checked through APIs or projections.

| Aggregate | Owner | Key fields | Indexes |
|---|---|---|---|
| Customer | Submission | `tenant_id`, `customer_id`, identity/contact data | tenant plus normalized name; external reference |
| Submission | Submission | `tenant_id`, `submission_id`, `customer_id`, status, version | tenant/status/updated time; tenant/customer |
| Quote | Quote | `tenant_id`, `quote_id`, `submission_id`, validity, status | tenant/submission/status; tenant/validity |
| Coverage option | Quote | `quote_id`, option code, limits, deductibles, terms hash | quote/option code |
| Comparison | Comparison | `tenant_id`, `comparison_id`, submission ID | tenant/submission/created time |
| Policy | Binding | `tenant_id`, `policy_id`, policy reference, status | unique tenant/policy reference; tenant/customer |
| FNOL | FNOL | `tenant_id`, `fnol_id`, policy ID, status | tenant/policy/status; tenant/created time |

All tables contain creation/update timestamps, actor IDs, tenant ID, and an optimistic-concurrency version. PII columns use database encryption at rest and application-level envelope encryption for highly sensitive identifiers.

### 5.2 Projections and documents

Cosmos DB stores workflow timeline and audit documents. Partitioning uses tenant plus aggregate identifiers, distributing high-volume tenants while preventing cross-tenant queries. Session consistency lets a broker see its own writes without the cost of global strong consistency. Audit documents use a 7-year immutable retention policy. Blob containers are private, encrypted with customer-managed keys, and organized by tenant, aggregate, and document ID.

Cosmos indexes cover tenant, aggregate, timestamp, event type, and status; large unqueried payload fields are excluded. Autoscale begins at 1,000 RU/s and scales to 10,000 RU/s. Change Feed updates workflow projections and analytics. Redis stores only short-lived reference data and comparison reads with TTLs of 5 minutes and 30 seconds respectively; cache misses query the owner.

### 5.3 Lifecycle and protection

- TLS 1.2 or newer in transit and AES-256 at rest; private endpoints for data services.
- PII is masked in logs; operational logs retain 30 days, security logs 2 years, and audit logs 7 years.
- Soft deletion is used for customer and submission records; hard deletion is controlled by legal-hold checks.
- PostgreSQL point-in-time recovery is retained 35 days; Cosmos continuous backup 30 days; Blob versioning and soft delete 30 days.

## 6. Security, Compliance and Resilience

### 6.1 Identity and authorization

Microsoft Entra ID authenticates brokers through OIDC authorization-code flow with PKCE. API Management validates issuer, audience, signature, expiry, and scopes. Services independently enforce resource authorization using tenant, agency membership, broker role, and record ownership. Roles are Broker, AgencyAdministrator, UnderwriterReviewer, ClaimsIntakeOperator, and ComplianceAuditor. Service-to-service calls use managed identities.

| Role | Submission | Quotes/comparison | Bind | FNOL | Audit |
|---|---|---|---|---|---|
| Broker | Own agency read/write | Own agency read/write | Own agency | Own agency | Own activity |
| AgencyAdministrator | Agency read/write | Agency read/write | Agency authority | Agency FNOL | Agency activity |
| UnderwriterReviewer | Assigned read/review | Assigned review | Assigned approval | None | Assigned activity |
| ClaimsIntakeOperator | Policy context read | None | None | Assigned read/update | FNOL activity |
| ComplianceAuditor | Scoped read-only | Scoped read-only | Scoped read-only | Scoped read-only | Full audit read |

Authorization decisions are logged with subject, tenant, resource, action, decision, reason code, and correlation ID. Break-glass access is time-limited and alerts compliance.

### 6.2 Security controls

WAF protection, rate limiting, CSP, HSTS, secure cookies, CSRF protection, and SameSite settings protect the browser boundary. Secrets and certificates are held in Key Vault with 90-day rotation. Images are signed and scanned in CI. Uploads enforce allow-listed MIME types, size limits, malware scanning, and quarantine before download. Sensitive data is excluded from URLs and masked in logs.

### 6.3 Resilience and disaster recovery

| Failure | Response | Target |
|---|---|---|
| Container failure | Health probes replace the instance | Under 60 seconds |
| Carrier outage | Circuit breaker and durable command queue | No loss; resume within 15 minutes of recovery |
| Service Bus outage | Retry after recovery and operator escalation | RPO 5 minutes |
| Primary region loss | Promote paired-region deployment and restore data | RTO 60 minutes, RPO 15 minutes |
| Bad deployment | Roll back to signed revision | Under 15 minutes |

Quarterly restore tests must demonstrate database and object recovery within the stated objectives. An ambiguous bind response is resolved by an idempotent status query before any retry.

## 7. Deployment Topology

The portal runs in separate development, test, staging, and production Azure subscriptions. Production uses zone-redundant managed services, private networking, separate secrets stores, policy enforcement, and staged CI/CD promotion with approval before production. A paired-region warm deployment and geo-redundant backups support the 60-minute recovery objective and 15-minute recovery-point objective. Monitoring is centralized in Azure Monitor and Application Insights. External carrier and claims connections leave through controlled outbound integration workers with managed identity, certificate rotation, circuit breakers, and allow-listed endpoints.

## 8. Observability

| Signal | What is measured | Tool | SLI / SLO or threshold | Alert and action |
|---|---|---|---|---|
| Metrics | Request rate, p95/p99 latency, 4xx/5xx rate, saturation, queue age | OpenTelemetry and Azure Monitor | API availability 99.9% monthly; p95 reads <300 ms; p95 writes <500 ms | Page on 5-minute availability <99.5% or 5xx >2%. |
| Metrics | Quote, bind and FNOL completion and pending age | Application Insights | 95% of commands accepted within 2 seconds; 95% external results within 30 seconds when healthy | Alert if pending age >5 minutes or completion <98%. |
| Logs | Business and security actions | Log Analytics | Material actions include correlation, actor, tenant, aggregate and outcome; PII masked | Alert on missing correlation or repeated denials. |
| Traces | Browser-to-service-to-dependency spans | OpenTelemetry | 99% of sampled error traces retain end-to-end correlation | Investigate slow dependency spans. |
| Messaging | Queue depth, oldest message age, retry and DLQ count | Service Bus metrics | Queue age <60 seconds; DLQ remains empty | Page on DLQ messages for 5 minutes. |
| Data | Database CPU, connections, RU use, cache hit ratio | Azure Monitor | PostgreSQL CPU <70%; Cosmos RU <70% ceiling; cache hit >80% | Scale or investigate hot partitions. |

Dashboards cover broker journey health, quote/bind/FNOL operations, integration dependencies, security, and capacity. Synthetic probes exercise login, submission save, quote status, policy lookup, and FNOL draft every 5 minutes from two locations.

## 9. Scalability and Capacity

| Component | Scaling dimension | Strategy | Trigger and limits | Bottleneck and mitigation |
|---|---|---|---|---|
| API Management | Requests and tenants | Managed scale and quotas | Scale at 70% capacity; 600 requests/minute/tenant | Protect services with quotas. |
| BFF | Concurrent sessions | Stateless horizontal replicas | CPU >60% for 5 minutes; 2–20 replicas | Signed tokens; short-lived cache only. |
| Domain services | API throughput | Horizontal replicas | CPU >65% or >100 concurrent requests/replica; 2–20 replicas | Separate reads from integration workers. |
| Integration workers | Queue backlog | Queue-length scaling | Oldest message >30 seconds or queue >100; 2–30 workers | Per-integration concurrency limits. |
| PostgreSQL | Transactions and storage | Compute scaling and indexes | CPU >70%, connections >75%, storage >70% | Query bounds and index review. |
| Cosmos DB | Audit/status writes | Autoscale RU | RU >70% or partition >10 GB; 1,000–10,000 RU/s | Tenant/aggregate partitioning. |
| Blob Storage | Evidence volume | Elastic storage and lifecycle | Alert at 70% budget; 25 MB/file cap | Lifecycle tiering and quarantine. |

Capacity baseline is 50 quote requests/second, 20 bind requests/second, 10 FNOL submissions/second, and 2,000 concurrent sessions. At 8 KB average transactional record size, 1.5 million new aggregate records per month produce approximately 12 GB raw data before indexes and audit events; provision 2x headroom for the first year. Load testing must sustain 2x baseline for 30 minutes while p95 API latency remains below 500 ms.

## 10. Module Dependencies

| Module | Responsibility | Internal dependencies | External dependencies | Type | Failure impact and fallback |
|---|---|---|---|---|---|
| Portal BFF | Broker-facing aggregation | Domain APIs | Entra ID, Redis | Sync REST/data | UI unavailable; retry safe requests. |
| Submission | Submission lifecycle | Audit, workflow | PostgreSQL | SQL/event | Draft operations unavailable. |
| Quote Orchestration | Quote requests/results | Submission, workflow, audit | Rating systems, Service Bus | REST/async | Pending state and retry. |
| Comparison | Comparable options | Quote, workflow | PostgreSQL/Redis | Data | Rebuild projection. |
| Binding | Policy bind | Quote, audit, workflow | Policy administration, Service Bus | REST/async | Status query prevents duplicate retry. |
| FNOL | Loss intake | Policy, document, audit | Claims intake, Service Bus | REST/async | Save draft; retry submission. |
| Workflow Status | User timeline | Domain event consumers | Cosmos DB, Service Bus | Async data | Replay events. |
| Document | Evidence metadata/access | Audit | Blob storage, scanner | Object/event | Quarantine and retry scan. |
| Audit | Immutable business trail | None | Cosmos DB | Async data | Queue and replay. |

The dependency direction is acyclic: the BFF calls domain services; domains publish to messaging; projections and audit consume events; adapters call external systems. No service reads another service's tables.

## 11. Requirements Traceability, Risks and Delivery Constraints

### 11.1 Traceability

| Requirement | Addressed in | Design element |
|---|---|---|
| BR-1.1–BR-1.7 | §§2, 3, 4, 5 | Submission Service, validation API, PostgreSQL aggregate, draft lifecycle. |
| BR-2.1–BR-2.6 | §§3, 4, 9 | Quote Orchestration, carrier adapter, idempotent commands, quote states. |
| BR-3.1–BR-3.4 | §§2, 3, 4 | Comparison Service and normalized comparison projection. |
| BR-4.1–BR-4.6 | §§3, 4, 6 | Binding Service, terms hash, policy record, status query. |
| BR-5.1–BR-5.6 | §§3, 4, 5, 6 | FNOL Service, policy validation, evidence storage, claims adapter. |
| NFR-SEC-01/02 | §6 | Entra ID, tenant authorization, encryption, private networking, masking. |
| NFR-AUD-01 | §§5, 8 | Append-only audit service and seven-year retention assumption. |
| NFR-DATA-01/02 | §§3, 5 | Immutable references, validation, optimistic concurrency, service ownership. |
| NFR-PERF-01 | §§4, 8, 9 | API targets, cache, horizontal scale and async offload. |
| NFR-AVAIL-01 | §§6, 7, 8 | Zone redundancy, queue retry, paired region, RTO/RPO. |
| NFR-UX-01 | §§3, 4, 8 | Explicit statuses, field errors, comparison and pending views. |
| NFR-COMP-01 | §§5, 6 | Retention, audit, access logging, legal-hold and data protection controls. |

### 11.2 Risks and mitigations

| Risk | Impact | Likelihood | Mitigation |
|---|---|---|---|
| Carrier contract/status behavior differs from assumptions | High | High | Confirm adapter contracts before build; contract-test each carrier. |
| Jurisdictional retention or privacy rules differ | High | High | Compliance review before production; configurable retention and legal hold. |
| Rating or bind latency exceeds portal targets | High | Medium | Async status model, timeouts, circuit breakers, and performance SLOs. |
| Duplicate bind or FNOL submission | High | Medium | Idempotency keys, unique constraints, and status reconciliation. |
| Hot tenant or audit partition | Medium | Medium | Tenant/aggregate partitioning, autoscale alerts, and load tests. |
| Incomplete field catalog | High | High | Versioned line-of-business schemas and readiness validation. |

### 11.3 Delivery constraints

Build in vertical slices: submission draft/validation; quote adapter and status; comparison; bind reconciliation; FNOL/evidence; then cross-cutting hardening. Each slice requires API contract tests, authorization tests, replay/idempotency tests, observability checks, and restore evidence before promotion. Carrier and claims sandbox credentials, approved field catalogs, and role matrices are prerequisites for integration completion.

## 12. Architecture Decision Records

### ADR-001: Use bounded services behind a portal BFF
- **Status:** Accepted
- **Date:** 2026-12-15
- **Context:** BR-1 through BR-5 require distinct workflows and external dependencies.
- **Decision:** Separate submission, quote, comparison, binding, FNOL, workflow, document, and audit modules behind a BFF.
- **Options considered:** Modular monolith — simpler deployment but larger change coupling; independent services — better isolation but higher operational cost.
- **Consequences:** Fault and ownership isolation; requires contracts, tracing, and deployment discipline.
- **Related:** §§2, 10; A-01.

### ADR-002: Use PostgreSQL for transactions and Cosmos DB for audit/status projections
- **Status:** Accepted
- **Date:** 2026-12-15
- **Context:** NFR-DATA-01 requires traceable relationships while NFR-AUD-01 requires append-oriented audit history.
- **Decision:** PostgreSQL owns transactional aggregates; Cosmos DB stores workflow and audit projections.
- **Options considered:** PostgreSQL only — strong relational model but less suitable for high-volume projections; Cosmos only — elastic projections but weaker multi-aggregate transaction model.
- **Consequences:** Correct consistency boundaries; dual-store operations require event replay and monitoring.
- **Related:** §5; NFR-DATA-01, NFR-AUD-01.

### ADR-003: Use Service Bus for durable commands and events
- **Status:** Accepted
- **Date:** 2026-12-15
- **Context:** Quote, bind and FNOL dependencies may be slow or unavailable; NFR-AVAIL-01 requires recovery without data loss.
- **Decision:** Use Service Bus queues/topics with retries, DLQ, sessions, and duplicate detection.
- **Options considered:** Synchronous-only REST — simpler but poor outage behavior; Event Hubs — high throughput but weaker workflow/DLQ semantics.
- **Consequences:** Resilient asynchronous work; eventual consistency and operational queue management are required.
- **Related:** §§3, 4, 6, 9.

### ADR-004: Isolate carrier integrations behind adapters
- **Status:** Accepted
- **Date:** 2026-12-15
- **Context:** BR-2 and BR-4 depend on carrier rating and policy systems with unspecified contracts.
- **Decision:** Define canonical portal contracts and per-system adapters with circuit breakers and idempotent status queries.
- **Options considered:** Carrier-specific models in domain services — fast initially but creates coupling; adapter layer — more code but stable domain model.
- **Consequences:** Easier carrier onboarding and safer failure handling; adapter contract tests are mandatory.
- **Related:** §4; A-02.

### ADR-005: Use Entra ID plus service-side tenant authorization
- **Status:** Accepted
- **Date:** 2026-12-15
- **Context:** NFR-SEC-01 requires broker, agency and operational access boundaries.
- **Decision:** Entra ID handles authentication and claims; every service enforces tenant/resource authorization.
- **Options considered:** Gateway-only authorization — simpler but insufficient for defense in depth; custom identity — greater control but higher security burden.
- **Consequences:** Stronger isolation and auditability; role and agency claims must be governed.
- **Related:** §6; A-01.

### ADR-006: Use Azure Container Apps rather than AKS
- **Status:** Accepted
- **Date:** 2026-12-15
- **Context:** The portal needs horizontal scaling but no Kubernetes-specific requirement was provided.
- **Decision:** Run stateless APIs and workers on Azure Container Apps with managed identity and queue-based scaling.
- **Options considered:** AKS — maximum control but higher platform operations; App Service — simpler web hosting but less natural worker scaling.
- **Consequences:** Lower operations burden and good workload scaling; fewer cluster-level controls than AKS.
- **Related:** §§2, 7, 9.

### ADR-007: Quarantine and scan uploaded evidence
- **Status:** Accepted
- **Date:** 2026-12-15
- **Context:** BR-1.5 and BR-5.2 permit supporting information and evidence; uploads may contain malware.
- **Decision:** Store private uploads in quarantine, scan before release, issue short-lived authorized access, and log every access.
- **Options considered:** Direct public upload — lower latency but unacceptable exposure; private storage without scanning — safer but insufficient malware control.
- **Consequences:** Safer evidence handling; users may experience scan delay and rejected files need clear remediation.
- **Related:** §§4, 5, 6.

### ADR-008: Use paired-region recovery with explicit RTO/RPO
- **Status:** Accepted
- **Date:** 2026-12-15
- **Context:** NFR-AVAIL-01 lacks supplied numbers, so A-05 establishes a critical-business baseline.
- **Decision:** Use zone redundancy in the primary region, geo-redundant backups, and a warm paired-region deployment for RTO 60 minutes and RPO 15 minutes.
- **Options considered:** Single region — lower cost but larger outage exposure; active-active multi-region — stronger availability but higher complexity and carrier consistency concerns.
- **Consequences:** Predictable recovery and cost; quarterly restore and failover exercises are required.
- **Related:** §§6, 7, 8; A-05.

## 13. Glossary and References

| Term | Definition |
|---|---|
| Submission | Structured customer, risk, requested coverage, and supporting information prepared for processing. |
| Quote | Pricing and coverage proposal associated with a submission. |
| Bind | Action that converts an eligible selected quote into a policy. |
| FNOL | First Notice of Loss, the initial report of an insured incident. |
| Terms hash | SHA-256 digest of the exact quote terms confirmed for binding. |
| DLQ | Dead-letter queue for messages that exceed delivery attempts or cannot be processed. |

**References:** Upstream BRD `BA-dynamic-agent/BRD.md`; user request; architect knowledge-base result on cloud-native P&C portals and FNOL. No intake documents were available. Open questions OQ-01–OQ-16 remain business-governance inputs and are represented here through explicit assumptions and configurable contracts.
