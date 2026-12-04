# Technical Specification Document
## Commercial Property Insurance Platform

**Date:** 2026-12-04  
**Version:** 1.0  
**Status:** Draft for architecture baseline  
**Architecture mode:** DEEP — five regulated insurance capabilities, money movement, sensitive records, seven external integration classes, and catastrophe-scale claims require production-grade treatment.

## 1. Document Approach

### 1.1 Project profile

- **Archetypes:** Transactional insurance platform, workflow/approval system, integration hub, document/evidence repository, event-driven operational platform, and reporting source.
- **Interaction styles:** REST/JSON APIs for user actions; asynchronous domain events and work queues; synchronous outbound REST integrations; object storage for evidence and policy documents.
- **Functional scope:** Property Quote, Building Coverage Management, Underwriting, Policy Administration, and Property Loss Claims, traced to BR-1.x through BR-6.1.1 in the upstream BRD.
- **Data profile:** Strongly consistent transactional policy and claim records; immutable audit events; large binary documents; read-heavy operational dashboards; PII, commercial-risk, financial and claim data.
- **Compliance/security:** Configurable jurisdictional forms and retention, RBAC, segregation of duties, immutable audit evidence, encryption, and least privilege. Specific jurisdictions remain an assumption.
- **Scale profile:** Baseline assumption of 250 concurrent users, 25 quote requests/second peak, 40 policy transactions/second peak, 60 claim updates/second peak, and a 10x catastrophe claim-ingestion burst.

### 1.2 Technology stack

| Concern | Choice | Source and rationale |
|---|---|---|
| Cloud | Microsoft Azure | Default stack; managed services reduce operational burden. |
| Runtime | Python 3.12 with async FastAPI services | Default stack; suitable for API-heavy workflows and asynchronous I/O. |
| Compute | Azure Container Apps with internal ingress and managed environments | Reduces Kubernetes operations while supporting independent service scaling. |
| API edge | Azure API Management | Centralized authentication, throttling, versioning, and partner policies. |
| Transactional data | Azure Database for PostgreSQL Flexible Server with private networking | ACID transactions, temporal policy versions, financial consistency, and relational reporting. |
| Document data | Azure Blob Storage with immutable retention policies | Cost-effective binary storage and legal-hold support. |
| Event/work queues | Azure Service Bus Premium topics, subscriptions, queues, and DLQs | Ordered business workflows, retries, duplicate detection, and isolation from transient dependencies. |
| Cache | Azure Cache for Redis | Low-latency reference/rating-result caching; never the system of record. |
| Identity/secrets | Microsoft Entra ID, Managed Identity, Azure Key Vault | Zero Trust identity and secretless service-to-service access. |
| Observability | OpenTelemetry, Azure Monitor, Application Insights, Log Analytics | Distributed traces, metrics, structured logs, and SLO alerting. |
| IaC/CI-CD | Terraform and GitHub Actions | Reproducible environments and controlled promotion. |

### 1.3 Tailoring decisions

| Topic | Decision | Signal |
|---|---|---|
| Event and messaging design | Included | Cross-domain lifecycle, audit, notifications, integrations, and catastrophe bursts. |
| State lifecycles | Included | Quote, policy transaction, and claim states are explicit in the BRD. |
| Data design | Included, exhaustive | Policy/claim money movement, temporal records, documents, and auditability. |
| External integrations | Included, exhaustive | Rating, property data, CRM, billing, payments, and adjusters. |
| Security and compliance | Included, exhaustive | Sensitive insurance data and jurisdictional controls. |
| Migration/cutover | Omitted | Upstream BRD explicitly excludes migration and legacy decommissioning. |
| Multi-region localization | Omitted as product scope | Jurisdictions, currencies, languages, and regions are not supplied; deployment supports regional expansion. |
| AI/ML | Omitted | No approved AI capability is required; rating/analytics remains an external dependency. |

### 1.4 Assumptions

- **A-01:** Initial deployment supports one Azure region with paired-region disaster recovery; multi-jurisdiction configuration is required, but jurisdiction selection is external to this design.
- **A-02:** Entra ID is the workforce identity provider; customer/broker federation uses OIDC/SAML through Entra External ID or an equivalent tenant-controlled federation.
- **A-03:** Existing rating, CRM, billing, payment, property-data, and adjuster systems expose authenticated HTTPS APIs or webhooks.
- **A-04:** Seven-year operational retention is used for policy, underwriting, claim and audit records; legal hold overrides deletion. Compliance owners must approve the period before production.
- **A-05:** The insurer supplies approved product rules, rates, forms, authorities, claim rules, and jurisdictional content as versioned configuration.

## 2. Purpose, Scope and Key Decisions

The platform is the authoritative workflow and data layer for commercial property insurance from submission through quote, underwriting, policy servicing, and property loss settlement. It is not a billing ledger, payment processor, CRM, external rating engine, or adjuster network; it integrates with those systems.

### 2.1 Scope

**In scope:** quote intake and pricing orchestration; building/property and coverage records; underwriting referral and decisions; policy issuance, endorsement, renewal and cancellation; FNOL, coverage verification, investigation, adjudication and settlement; documents/evidence; audit; reporting APIs; security and operational controls.

**Out of scope:** personal lines; legal interpretation; rate/form authoring; payment processing; billing ledger ownership; migration/cutover; organizational change; implementation code; user stories and test cases.

### 2.2 Key decisions

| Decision | Choice | ADR |
|---|---|---|
| Domain boundaries | Separate services with ownership by insurance capability | ADR-001 |
| Transactional store | PostgreSQL per service schema/database boundary, no shared write tables | ADR-002 |
| Integration pattern | REST for commands/queries and Service Bus for durable events/work | ADR-003 |
| Document handling | Blob Storage with metadata in PostgreSQL | ADR-004 |
| Runtime | Container Apps rather than self-managed Kubernetes | ADR-005 |
| Identity and authorization | Entra ID OAuth2/OIDC plus service-scoped RBAC/ABAC | ADR-006 |
| Temporal policy truth | Bitemporal-effective policy terms and immutable transaction versions | ADR-007 |
| Resilience | Outbox/inbox idempotency, retries, DLQs, and regional recovery | ADR-008 |

### 2.3 System architecture

```mermaid
flowchart LR
    subgraph channels["Channels"]
        portal["Broker and Insured Portal"]
        ops["Operations Workbench"]
    end
    subgraph edge["Edge"]
        apim["Azure API Management"]
        identity["Microsoft Entra ID"]
    end
    subgraph services["Insurance Domain Services"]
        quote["Property Quote Service"]
        building["Building Coverage Service"]
        uw["Underwriting Service"]
        policy["Policy Administration Service"]
        claims["Property Loss Claims Service"]
        docs["Document and Evidence Service"]
        workflow["Workflow and Rules Service"]
    end
    subgraph platform["Platform Services"]
        bus["Azure Service Bus"]
        cache["Azure Cache for Redis"]
        audit["Audit Service"]
        notify["Notification Service"]
    end
    subgraph data["Data Tier"]
        sql[("Azure Database for PostgreSQL")]
        cosmos[("Azure Cosmos DB")]
        blob[("Azure Blob Storage")]
    end
    subgraph external["External Systems"]
        rating(("Rating and Analytics"))
        propdata(("Property Risk Data"))
        crm(("CRM"))
        billing(("Billing"))
        payments(("Payment Provider"))
        adjuster(("External Adjuster"))
    end
    portal --> apim
    ops --> apim
    identity --> apim
    apim --> quote
    apim --> building
    apim --> uw
    apim --> policy
    apim --> claims
    quote --> building
    quote --> uw
    uw --> policy
    policy --> claims
    quote --> workflow
    uw --> workflow
    policy --> workflow
    claims --> workflow
    quote --> rating
    quote --> propdata
    policy --> crm
    policy --> billing
    claims --> payments
    claims --> adjuster
    quote --> sql
    building --> sql
    uw --> sql
    policy --> sql
    claims --> sql
    docs --> blob
    quote --> docs
    uw --> docs
    policy --> docs
    claims --> docs
    workflow --> bus
    bus --> audit
    bus --> notify
    sql --> cosmos
    services --> cache
```

### 2.4 Component responsibilities

| Component | Responsibility | Owns data |
|---|---|---|
| Property Quote | Submission intake, completeness, coverage selection, rating orchestration, quote lifecycle | Submission, quote, pricing snapshot |
| Building Coverage | Property/building/component inventory and coverage associations | Building, property, component, coverage reference |
| Underwriting | Guideline checks, referrals, decision authority, rationale and conditions | Risk assessment, referral, decision |
| Policy Administration | Policy issuance and temporal lifecycle transactions | Policy aggregate, terms, endorsements, versions |
| Claims | FNOL, coverage verification, investigation, adjudication, settlement | Claim aggregate, reserves, settlement |
| Document/Evidence | Malware-scanned upload, metadata, retrieval and retention | Document metadata; Blob holds bytes |
| Workflow/Rules | Versioned rules, task assignment and human approvals | Workflow instance, rule version, task |
| Audit | Append-only business/security/integration evidence | Audit events |
| Notification | Templates and delivery status | Notification request/status |

## 3. End-to-End Domain Flows

### 3.1 Quote-to-policy flow

The quote service validates required submission information, obtains property data and pricing, and creates an underwriting task. An approved underwriting decision is required before binding. Policy Administration creates an immutable policy version and publishes a policy-issued event; billing and CRM synchronization is asynchronous and replayable.

### 3.2 Property loss claim flow

Claims intake records the FNOL, resolves policy terms effective on the loss date, stores and scans evidence, assigns investigation when required, records coverage analysis and authority approval, and submits an approved settlement. Payment status is received through a signed callback. Claims move through `FNOL_RECEIVED`, `COVERAGE_REVIEW`, `INVESTIGATION`, `ADJUDICATION`, `SETTLEMENT_PENDING`, `SETTLED`, and `CLOSED`, with `DENIED` and `REFERRED` outcomes. Every transition records actor, timestamp, reason, and source version.

### 3.3 State transition controls

| Aggregate | Allowed transitions | Guard |
|---|---|---|
| Quote | Draft → Under Review → Quoted; Under Review → Referred/Declined; Quoted → Accepted/Expired/Withdrawn | Required fields, rating result, underwriting decision |
| Policy | Pending Issuance → In Force → Endorsed/Renewed; In Force → Cancelled/Expired | Approved quote, effective-date validation, issuance checks |
| Claim | FNOL Received → Coverage Review → Investigation → Adjudication → Settlement Pending → Settled/Closed | Policy snapshot, evidence, authority, payment acknowledgment |

## 4. Interfaces and Integration Contracts

APIs are versioned under `/v1`, use JSON, OAuth2 access tokens, correlation IDs, and idempotency keys for commands. RFC 7807 problem details are used for safe errors. Interactive users are limited to 100 requests per minute and partner clients to 1,000 requests per minute.

| Interface | Purpose | Key data | Success and failure behavior |
|---|---|---|---|
| Submission interface | Create and retrieve quotes | Insured, property, coverage, pricing, status | Validation errors are synchronous; rating failures create a review task. |
| Building interface | Maintain building and component data | Location, construction, occupancy, components, effective dates | Optimistic version conflict requires refresh and retry. |
| Underwriting interface | Record risk checks and decisions | Guidelines, risk factors, authority, rationale, conditions | Unauthorized decisions are rejected and audited. |
| Policy interface | Issue and service policies | Terms, versions, endorsements, renewal, cancellation | Effective-date and issuance validations precede commit. |
| Claims interface | Record FNOL through settlement | Loss, policy snapshot, evidence, decision, payment | Duplicate FNOL and invalid coverage are routed to controlled review. |
| Document interface | Manage evidence and policy documents | Metadata, content hash, scan result, retention class | Malware or unsupported content is quarantined. |

### 4.1 Domain events

| Event family | Producer | Consumers | Contract |
|---|---|---|---|
| Quote created, rated, expired | Quote | Workflow, underwriting, reporting | At-least-once; event ID and aggregate version |
| Underwriting decision recorded | Underwriting | Quote, policy, audit | Ordered per submission |
| Policy issued, endorsed, cancelled, renewed | Policy | Billing, CRM, claims, audit | Durable topic; replayable for seven days |
| Claim reported, adjudicated, settlement approved, settlement paid | Claims | Notifications, finance, audit, reporting | Idempotent consumers |
| Document accepted or rejected | Documents | Owning service and audit | Scan result required |

Every event carries an event ID, schema version, timestamp, producer, tenant, aggregate ID and version, correlation ID, and payload. Documents and payment credentials are never embedded. Consumers record processed event IDs before side effects. Failed messages are dead-lettered after five attempts and replayed only after operator review.

### 4.2 External integration controls

| Integration | Protocol/authentication | Timeout/retry | Fallback |
|---|---|---|---|
| Rating and analytics | HTTPS REST, mTLS and workload identity | 5 seconds; two retries | Manual rating task and provider-reference reconciliation |
| Property risk data | HTTPS REST, private endpoint where available | 5 seconds; two retries | Stale data only with explicit underwriter override |
| CRM | Service Bus subscription or REST adapter | Five retries and dead-letter queue | Outbox replay and daily count reconciliation |
| Billing | Service Bus events plus inquiry API | Five retries and dead-letter queue | Billing-sync exception and operator replay |
| Payment provider | REST plus signed callback | Three retries with idempotency key | Settlement remains pending until reconciled |
| External adjuster | HTTPS REST and webhook | Three retries | Manual assignment queue |

## 5. Data Architecture

### 5.1 Storage ownership

| Data | Store | Key/partition/index strategy | Consistency and retention |
|---|---|---|---|
| Quote, underwriting and policy transactions | PostgreSQL schemas owned by each service | UUID primary keys; indexes on tenant, status, effective dates, policy number, submission ID | ACID within service; seven years plus legal hold |
| Claims and settlement records | PostgreSQL claims schema | Index claim number, policy number, loss date, status, catastrophe ID | ACID for adjudication and settlement; seven years plus legal hold |
| Documents/evidence | Blob Storage | Path includes tenant, aggregate type and ID; SHA-256 content hash in metadata | Immutable retention; quarantine until scan passes |
| Audit events | Append-only audit store in PostgreSQL plus archive | Time and aggregate indexes; restricted write identity | Seven years, immutable archive and legal hold |
| Operational projections | Cosmos DB read model | Partition key `/tenantId`; hierarchical key `/tenantId/aggregateId` for large tenants | Session consistency; rebuildable from events |
| Reference/rating cache | Redis | Keys include tenant, product, version and effective date; TTL 15 minutes | Non-authoritative; cache miss recomputes |

Cosmos DB is used only for rebuildable projections, not authoritative policy or financial state. Its indexing policy includes only query paths for tenant, aggregate ID, status, effective date and last-updated time; large document and free-text paths are excluded. Autoscale starts at 1,000 RU/s and caps at 10,000 RU/s per projection container. Change Feed updates reporting projections and alerts. PostgreSQL uses read replicas for reporting and partitioned audit/event tables by month.

### 5.2 Core entity relationships

- An insured owns many submissions, policies and claims.
- A submission contains one or more property locations and buildings, selected coverages, pricing snapshots and underwriting assessments.
- A policy contains temporal versions, covered properties, terms, endorsements, conditions and exclusions.
- A claim references a policy and stores a policy-term snapshot at the loss date; it does not depend on a mutable current policy view.
- Documents reference an aggregate by type and ID and are never stored inline in transactional rows.

Data integrity controls include foreign keys within service boundaries, immutable version rows, optimistic concurrency with ETags, duplicate detection on external references, effective-date overlap constraints, and an outbox table in every service. Cross-service consistency is eventual and reconciled through event IDs and aggregate versions.

## 6. Security, Compliance and Privacy

### 6.1 Identity and authorization

- Entra ID issues OIDC/OAuth2 tokens; service identities use managed identities rather than stored secrets.
- API Management validates issuer, audience, expiry, scopes and rate limits before forwarding.
- Authorization combines role, tenant, assignment and resource ownership. Claims adjusters see assigned claims; underwriters see assigned submissions; compliance has read-only evidence access.
- Segregation of duties prevents the same actor from approving an underwriting decision and issuing an exception-bound policy, or approving and releasing their own settlement.
- Privileged access is just-in-time, time limited to four hours, requires approval, and is reviewed weekly.

### 6.2 Protection controls

- TLS 1.2 or higher in transit; AES-256 platform encryption at rest; customer-managed keys in Key Vault for PostgreSQL, Blob and Cosmos where supported.
- Private endpoints and VNet integration isolate databases, storage, and provider adapters. Public database access is disabled.
- PII and financial values are masked in logs; payment credentials are tokenized by the payment provider and never persisted.
- Blob uploads are limited to 100 MB per object, allow-listed media types, malware scanned, content hashed, and quarantined until accepted.
- Audit events include actor/service identity, action, resource, timestamp in UTC, correlation ID, outcome, and before/after values for material changes.

### 6.3 Compliance configuration

Product forms, rules, retention classes, notices, authority limits and jurisdiction applicability are versioned configuration. Releases require dual approval from product and compliance owners. Legal holds prevent deletion. Audit exports are read-only, signed, and available within four hours of request.

## 7. Deployment, Resilience and Disaster Recovery

### 7.1 Environments and topology

Terraform provisions separate development, test, staging and production subscriptions or resource groups. Production runs in an Azure region with paired-region backups. Container Apps use separate revisions for blue/green deployment. Databases, Service Bus Premium, Key Vault, storage and monitoring use private networking and zone redundancy where available.

CI/CD gates include dependency scanning, secret scanning, unit and contract tests, database migration checks, container image signing, IaC plan approval, security review, and staged canary deployment. Rollback means routing traffic to the previous immutable revision and applying only backward-compatible migrations.

### 7.2 Failure handling and DR

| Failure | Detection | Recovery |
|---|---|---|
| Service instance failure | Health probe and error-rate alert within 2 minutes | Container Apps restart and scale-out; no local state |
| Provider outage | Circuit breaker and dependency SLO breach | Queue work, expose review state, replay after recovery |
| Message failure | Dead-letter count and age | Operator-corrected replay with idempotency checks |
| Database failure | Connection and replica health | Zone failover; restore from encrypted backups if needed |
| Region outage | Synthetic probes and Azure health signal | Restore in paired region using replicated container images, IaC and backups |
| Data corruption | Integrity checks and audit reconciliation | Point-in-time restore to isolated database and controlled replay |

Targets: RTO ≤ 60 minutes for quote/policy/claims APIs; RPO ≤ 15 minutes for transactional data; RPO ≤ 5 minutes for audit/outbox events; 99.95% monthly availability for core APIs excluding approved maintenance. Quarterly restore tests and semiannual regional recovery exercises are required.

## 8. Quantified Non-Functional Requirements

| ID | Target | Design mechanism | Verification |
|---|---|---|---|
| NFR-PERF-01 | Read APIs p95 ≤ 300 ms and p99 ≤ 750 ms; command APIs p95 ≤ 700 ms excluding provider waits; async work begins ≤ 60 seconds | Redis reference cache, indexed PostgreSQL, async provider calls and queues | Load test at 25 quote, 40 policy and 60 claim updates/second |
| NFR-THROUGHPUT-01 | Sustain 125 peak business commands/second and 600 claim intake events/second for 30 minutes | Stateless services, Service Bus partitions, autoscale | 10x catastrophe burst test |
| NFR-AVAIL-01 | 99.95% monthly core API availability | Zone redundancy, health probes, retries and paired-region recovery | Monthly SLO computation |
| NFR-SEC-01 | 100% API calls authenticated; 0 critical/high unresolved security findings at release | Entra, APIM, RBAC, private networking, scanning | Automated security and penetration tests |
| NFR-AUD-01 | 100% material decisions and changes produce an audit event within 5 seconds | Transactional outbox and audit consumer | Reconciliation of command and audit counts |
| NFR-DATA-01 | ≥99.99% successful event deduplication; 0 overlapping effective policy versions | Inbox/outbox, unique event IDs, database constraints | Fault-injection and integrity tests |
| NFR-COMP-01 | Audit export ≤4 hours; retention enforcement 100% of sampled records | Immutable storage, retention classes and legal holds | Quarterly compliance sample |
| NFR-DR-01 | RTO ≤60 minutes; RPO ≤15 minutes transactional and ≤5 minutes audit/outbox | Paired region, backups and replay | Semiannual DR exercise |
| NFR-COST-01 | Production platform budget target ≤ USD 35,000/month at baseline assumptions, excluding external vendor charges | Managed services, autoscale ceilings and cost alerts | Monthly FinOps review; alert at 80% and 100% |

## 9. Observability and Operations

| Signal | What is measured | Tool | SLI/SLO or threshold | Alert and action |
|---|---|---|---|---|
| Metrics | Request rate, latency, errors, saturation, queue age, provider failures, DB connections | OpenTelemetry, Azure Monitor | Core API availability 99.95%; p95 targets in NFR-PERF-01 | Page on 5-minute burn-rate breach; scale or invoke runbook |
| Business metrics | Quote completeness, underwriting age, policy issuance errors, FNOL age, claim cycle time, settlement pending | Application Insights custom metrics | 95% of quote commands complete within 2 minutes excluding manual referral | Operations dashboard and workflow escalation |
| Logs | Structured command, decision, integration and security outcomes with correlation ID | Log Analytics | 100% material decisions have an audit correlation | Alert on missing audit ratio >0.1% in 15 minutes |
| Traces | End-to-end trace across APIM, services, queues and providers | OpenTelemetry/Application Insights | 95% of sampled requests have complete trace context | Investigate dependency latency and retry storms |
| Audit | Event count, append latency, export status, retention/hold actions | Audit service and Log Analytics | Audit event ≤5 seconds; export ≤4 hours | Compliance alert on gap or export failure |
| Queue health | Active, deferred and dead-letter messages; oldest age | Service Bus metrics | Oldest critical queue message <60 seconds; DLQ = 0 unreviewed >15 minutes | Page owning team; pause replay until cause fixed |

Dashboards are separated into platform health, quote/underwriting, policy/billing, claims/catastrophe, security and compliance. Logs retain 30 days hot and 13 months searchable; immutable audit records follow the seven-year retention assumption. PII is masked before export. Runbooks cover dependency outage, DLQ replay, payment reconciliation, policy version conflict, catastrophe surge and regional recovery.

## 10. Scalability and Capacity

| Component | Scaling dimension | Strategy | Trigger and limits | Bottleneck and mitigation |
|---|---|---|---|---|
| API Management | Requests/second | Consumption units and throttling | Scale at 70% capacity; ceiling 1,500 requests/second | Policy evaluation; cache public/reference policies |
| Domain services | CPU, concurrency, request rate | Container Apps replicas | CPU >70% or concurrent requests >80 per replica; min 2, max 20 replicas | Provider latency; async offload |
| Claims service | Claim-ingest burst | KEDA Service Bus scaler | Queue >100 messages for 2 minutes; min 3, max 40 replicas | Evidence and external adjusters; partition work |
| Service Bus | Message throughput | Premium messaging units and partitions | CPU >70% or oldest message >60 seconds; 2–8 messaging units | Hot sessions; partition by tenant and aggregate |
| PostgreSQL | Connections, CPU, storage | Primary plus read replicas and storage autoscale | CPU >65%, connections >70%, storage >70%; max 2 TB initial | Write serialization; service-owned schemas and partitioning |
| Cosmos projections | RU/s and data volume | Autoscale RU and hierarchical partitioning | RU utilization >70%; 1,000–10,000 RU/s per container | Hot tenant; partition by tenant and aggregate |
| Blob Storage | Bytes and operations | Automatic storage scaling and lifecycle tiers | Hot-to-cool after 90 days; archive after 365 days when retention permits | Large uploads; size and type limits |
| Redis | Memory and hit rate | Clustered cache | Memory >75% or hit rate <85%; 2–6 shards | Stale keys; TTL and versioned keys |

Capacity basis is 250 concurrent users, 125 peak synchronous commands/second, and 600 claim events/second for 30 minutes. At an estimated 12 KB average transactional row/event, 125 commands/second creates approximately 135 GB/year before indexes and documents; claim evidence is excluded because it is stored in Blob. Load tests must run at 2x sustained baseline and 10x claim burst. Services remain stateless; work state is in PostgreSQL or Service Bus.

## 11. Module Dependencies

| Module | Responsibility | Internal dependencies | External dependencies | Type | Failure impact and fallback |
|---|---|---|---|---|---|
| Property Quote | Submission and pricing orchestration | Building Coverage, Underwriting, Workflow | Rating, property data, PostgreSQL, Redis | REST/data/async | Quote becomes reviewable exception; no unqualified final quote |
| Building Coverage | Property and component truth | Workflow | PostgreSQL, Redis | data | Cached reads expire; writes queue for retry |
| Underwriting | Risk checks and decisions | Building Coverage, Workflow | Risk data, documents, PostgreSQL | REST/data/async | Referral task and manual review |
| Policy Administration | Issuance and servicing | Underwriting, Building Coverage, Workflow | Billing, CRM, Documents, PostgreSQL | REST/data/async | Policy event replay and sync exception |
| Claims | FNOL through settlement | Policy, Documents, Workflow | Payment provider, adjuster, PostgreSQL | REST/data/async | Pending state, manual investigation or reconciliation |
| Documents and Evidence | Secure content handling | Audit | Blob, malware scanner | data/async | Quarantine and retry |
| Workflow and Rules | Versioned rules and tasks | Audit | Service Bus, PostgreSQL | async/data | Stop finalization and create operator task |
| Audit | Immutable evidence | None | Service Bus, PostgreSQL/archive | async/data | Local outbox retains events until audit recovers |
| Notifications | User/system notices | None | Service Bus, notification provider | async | Retry and status dashboard |

```mermaid
flowchart LR
    subgraph api["API Layer"]
        edge["API Management"]
    end
    subgraph domains["Domain Modules"]
        quote["Property Quote"]
        building["Building Coverage"]
        uw["Underwriting"]
        policy["Policy Administration"]
        claims["Property Loss Claims"]
        docs["Documents and Evidence"]
        workflow["Workflow and Rules"]
    end
    subgraph platform["Platform Modules"]
        audit["Audit"]
        notify["Notifications"]
        bus["Service Bus"]
    end
    subgraph stores["Stores"]
        pg[("PostgreSQL")]
        blob[("Blob Storage")]
        cache[("Redis")]
    end
    ext(("External Providers"))
    edge -->|"REST"| quote
    edge -->|"REST"| building
    edge -->|"REST"| uw
    edge -->|"REST"| policy
    edge -->|"REST"| claims
    quote -->|"REST"| building
    quote -->|"REST"| uw
    uw -->|"REST"| policy
    policy -->|"REST"| claims
    quote -.->|"event"| bus
    uw -.->|"event"| bus
    policy -.->|"event"| bus
    claims -.->|"event"| bus
    bus -.->|"event"| audit
    bus -.->|"event"| notify
    quote -->|"data"| pg
    building -->|"data"| pg
    uw -->|"data"| pg
    policy -->|"data"| pg
    claims -->|"data"| pg
    docs -->|"data"| blob
    domains -->|"cache"| cache
    quote -->|"REST"| ext
    policy -->|"REST"| ext
    claims -->|"REST"| ext
```

The dependency graph is acyclic at the command layer. Cross-domain updates return through events rather than direct reverse calls; policy terms are snapshotted into claims to avoid a claims-to-policy write cycle.

## 12. Architecture Decision Records

### ADR-001: Separate insurance bounded contexts
- **Status:** Accepted
- **Date:** 2026-12-04
- **Context:** BR-1.x through BR-5.x span distinct ownership, workflows and scaling patterns.
- **Decision:** Use separate Quote, Building Coverage, Underwriting, Policy, Claims, Documents and Workflow services.
- **Options considered:** Monolith — simpler deployment but coupled releases and authorization; separate services — independent ownership and scaling with higher operational complexity.
- **Consequences:** Clear data ownership and failure isolation; distributed tracing, contracts and eventual consistency are required.
- **Related:** §2.3, §11, ADR-003

### ADR-002: PostgreSQL for authoritative transactional records
- **Status:** Accepted
- **Date:** 2026-12-04
- **Context:** Policy versions, claims decisions and settlement records need ACID integrity and temporal queries.
- **Decision:** Use PostgreSQL service-owned schemas and enforce cross-service access through APIs/events.
- **Options considered:** Cosmos-only — elastic scale but weaker relational temporal constraints; PostgreSQL — strong transactions and SQL with deliberate scaling.
- **Consequences:** Reliable financial state and effective-date constraints; read replicas and partitioning are needed for scale.
- **Related:** §5, §8, ADR-007

### ADR-003: Service Bus for durable domain events
- **Status:** Accepted
- **Date:** 2026-12-04
- **Context:** Audit, notifications, billing, CRM and catastrophe claims need durable asynchronous processing.
- **Decision:** Use Service Bus topics, subscriptions, retries, sessions where ordering is needed, and DLQs.
- **Options considered:** Direct REST only — simple but tightly coupled and fragile during outages; Service Bus — durable and replayable with operational overhead.
- **Consequences:** Better resilience and burst absorption; idempotent consumers and replay operations are mandatory.
- **Related:** §4.1, §7, §10

### ADR-004: Blob Storage for documents and evidence
- **Status:** Accepted
- **Date:** 2026-12-04
- **Context:** Claims and underwriting require potentially large evidence and policy documents.
- **Decision:** Store bytes in Blob with metadata, hashes, scanning, immutability and legal holds.
- **Options considered:** PostgreSQL large objects — transactional but expensive at scale; Blob — scalable and lifecycle-aware.
- **Consequences:** Lower cost and stronger retention controls; metadata/content consistency is managed by a document state machine.
- **Related:** §5, §6

### ADR-005: Azure Container Apps runtime
- **Status:** Accepted
- **Date:** 2026-12-04
- **Context:** Ten independently scalable APIs/workers are needed without a stated requirement for Kubernetes-specific extensions.
- **Decision:** Deploy containerized FastAPI services on Container Apps with KEDA-driven scaling.
- **Options considered:** AKS — maximum control but higher platform ownership; Container Apps — managed ingress/scaling with less control.
- **Consequences:** Faster operations and lower baseline effort; complex service mesh features may require future AKS migration.
- **Related:** §1.2, §7, §10

### ADR-006: Entra ID and managed identities
- **Status:** Accepted
- **Date:** 2026-12-04
- **Context:** BR-6.1.1 and NFR-SEC-01 require role-restricted access and service identity.
- **Decision:** Use Entra OAuth2/OIDC for users and managed identities for services; enforce scopes plus resource authorization.
- **Options considered:** Custom JWT — full control but greater security risk; Entra — managed identity lifecycle and enterprise federation.
- **Consequences:** Strong centralized identity; role and tenant mappings must be governed and tested.
- **Related:** §6, ADR-005

### ADR-007: Snapshot policy terms at claim creation
- **Status:** Accepted
- **Date:** 2026-12-04
- **Context:** BR-5.1.2 requires coverage verification against terms applicable on the loss date, while policies may later change.
- **Decision:** Claims persist an immutable policy-term snapshot and source policy version.
- **Options considered:** Live policy reads — simple but historical results can change; immutable snapshot — reproducible decisions with extra storage.
- **Consequences:** Defensible claim adjudication; correction requires governed restatement and audit evidence.
- **Related:** §3.2, §5.2, §8

### ADR-008: Outbox/inbox and idempotency for cross-service consistency
- **Status:** Accepted
- **Date:** 2026-12-04
- **Context:** At-least-once delivery and provider retries can otherwise duplicate policy, claim or payment effects.
- **Decision:** Commit business change and outbox event atomically; consumers use inbox uniqueness and external idempotency keys.
- **Options considered:** Distributed transactions — strong consistency but poor cross-system support; outbox/inbox — reliable eventual consistency with operational replay.
- **Consequences:** Duplicate effects are prevented and outages are recoverable; every service must implement the pattern consistently.
- **Related:** §4.1, §5, §7, §10

## 13. Requirements Traceability

| Requirement group | Design response |
|---|---|
| BR-1.1.1–BR-1.2.3 Property Quote | Quote service, rating/property adapters, validation, quote lifecycle, §3–§4 |
| BR-2.1.1–BR-2.2.2 Building Coverage | Building Coverage service, temporal records, §5 |
| BR-3.1.1–BR-3.2.2 Underwriting | Underwriting service, workflow/rules, authority controls, §3–§4 and §6 |
| BR-4.1.1–BR-4.2.3 Policy Administration | Policy service, versioned terms, billing/CRM events, §3–§5 |
| BR-5.1.1–BR-5.2.4 Property Loss Claims | Claims service, policy snapshot, evidence, settlement integration, §3–§4 |
| BR-6.1.1 and NFR-SEC-01 | Entra, RBAC/ABAC, SoD, encryption, §6 |
| NFR-PERF-01, NFR-AVAIL-01, NFR-DATA-01 | Indexed data, async queues, redundancy, idempotency, §7–§10 |
| NFR-COMP-01 and NFR-AUD-01 | Versioned configuration, immutable audit, retention/legal hold, §6 and §9 |
| OBJ-01–OBJ-06 | Operational dashboards, business metrics and SLOs in §9 |

## 14. Risks, Assumptions and Delivery Controls

| Risk | Impact | Mitigation |
|---|---|---|
| Jurisdictional rules and forms are not yet specified | Non-compliant issuance or claims | Treat forms/rules as versioned configuration; compliance approval gate before production |
| External provider contracts or SLAs differ from assumptions | Delayed quotes or synchronization | Contract tests, circuit breakers, queues, manual exception paths and reconciliation |
| Catastrophe surge exceeds capacity | Claims backlog and customer delay | 10x load test, KEDA scaling to 40 claim replicas, priority queues and adjuster fallback |
| Incorrect authority or role mapping | Unauthorized decisions | Dual approval, SoD policies, weekly privileged review and audit reconciliation |
| Policy effective-date conflict | Incorrect coverage outcome | Database exclusion constraints, immutable versions and temporal test suite |
| Distributed operations are too complex | Slow incident recovery | Managed services, runbooks, dashboards, quarterly game days and clear service ownership |

Delivery gates: architecture review; product/rate/form approval; security threat model; interface contract approval; data model review; performance and catastrophe tests; DR exercise; compliance evidence review; controlled production canary.

## 15. Glossary

| Term | Definition |
|---|---|
| FNOL | First Notice of Loss, the initial report of a property loss. |
| Endorsement | A transaction that changes policy terms during a policy period. |
| Coinsurance | A policy condition relating the insured value to the covered limit. |
| Policy-term snapshot | Immutable terms captured for the date relevant to a claim decision. |
| Underwriting referral | Escalation for authority, guideline or material-risk review. |
| Outbox/inbox | Reliability pattern that publishes committed changes and deduplicates consumers. |
