# Technical System Design (TSD)

## Project: Property & Casualty Insurance Broker Portal
**Version:** 1.0  
**Date:** 2026-12-08

### Purpose
This document provides the production-ready technical system architecture for a web-based portal enabling insurance brokers to create customer submissions, generate/comparisons of quotes, bind policies, and submit FNOL (First Notice of Loss) claims. It defines the architecture, cloud patterns, functional decomposition, data design, API integrations, NFRs (quantified), observability, scalability, module dependencies, and rationale (ADRs).

---

## 1. System Architecture Overview

### 1.1 Decomposition & Domain Boundaries

The solution is implemented as a microservices-based, event-driven system in Azure, with explicit domain segregation:

- **Submission Service:** Handles customer submission intake, validation, and enrichment.
- **Quoting Service:** Core rating engine; generates and compares coverage options and premiums.
- **Binding Service:** Policy binding workflow; ensures compliance, updates policy state.
- **FNOL Service:** Manages First Notice of Loss claim registration, claim number allocation, data validation, adjuster assignment.
- **Reporting & Audit Service:** Dashboards, audit trails, operational metrics for compliance/management.
- **Portal API Gateway:** Central ingress for all UI/API traffic, authentication, and routing.
- **User Authentication & Identity Service:** Role-based access, SSO, integrated with Azure AD/B2C as needed.

### 1.2 Technology Stack
| Area                  | Chosen Stack                          | Rationale                                                            |
|-----------------------|---------------------------------------|-----------------------------------------------------------------------|
| Cloud                 | Azure                                 | Managed PaaS; resilience, security, cost-efficiency                   |
| API Layer             | FastAPI, OpenAPI 3+                   | Async & performant, OpenAPI contract, Azure App Service               |
| Data - NoSQL          | Azure Cosmos DB                       | Flexible for submissions/FNOL, hierarchical partitioning              |
| Data - Relational     | Azure PostgreSQL                      | Policies, quoting, regulatory snapshots, reporting                    |
| Caching               | Azure Redis                           | Session, quote caching                                               |
| Event/Messaging       | Azure Event Hubs, Service Bus         | Decoupled workflows; event-driven CQRS                                |
| IaC                   | Terraform                             | Standard, reproducible infrastructure                                 |
| CI/CD                 | GitHub Actions, Azure DevOps          | Automated build, deploy, auditability                                 |
| Observability         | OpenTelemetry, Azure Monitor, Prometheus | Unified tracing, metrics, alerting                                 |
| Security              | Zero Trust, Azure AD, Key Vault, RBAC | Secure authN/Z, credential mgmt, regulatory compliance                |

### 1.3 Major Integration Points & Patterns
- All user traffic via Portal API Gateway (Azure APIM/App Gateway).
- Microservice comms: Async (event buses for core flows), sync (gRPC/REST for queries as required).
- Legacy policy/claims system: Secure API adapters (REST), asynchronous policy/claim events.
- Observability and logging: Centralized (Application Insights, Prometheus scrape/exporters).

### 1.4 Solution Diagram

```mermaid
flowchart TB
    subgraph azure["Azure Cloud"]
        api["Portal API Gateway (Azure APIM)"]
        subgraph ms["Microservices Layer"]
            submission["Submission Service"]
            quoting["Quoting Service"]
            binding["Binding Service"]
            fnol["FNOL Service"]
            reporting["Reporting & Audit Service"]
        end
        auth["Identity Service (Azure AD/B2C)"]
        cosmos["Cosmos DB"]
        pg["Azure PostgreSQL"]
        redis["Azure Redis Cache"]
        eventhub["Event Hubs/Service Bus"]
        observ["Observability Stack (OpenTelemetry/Azure Monitor)"]
    end
    web["Broker Portal (Web)"] --> api
    api --> submission
    api --> quoting
    api --> binding
    api --> fnol
    api --> reporting
    api --> auth
    submission --> cosmos
    quoting --> pg
    quoting --cache--> redis
    binding --> pg
    fnol --> cosmos
    fnol --> pg
    submission --events--> eventhub
    quoting --events--> eventhub
    binding --events--> eventhub
    fnol --events--> eventhub
    ms --> observ
    api --> observ
    cosmos --> observ
    pg --> observ
    redis --> observ
    eventhub --> observ
    eventhub --"Legacy Policy/Core Systems"--> legacy["Core Insurance System (Integration APIs)"]
```

---

## 2. Functional & Non-Functional Requirements Mapping

### 2.1 Functional Requirements (BRD Traceability)

| #  | Business Capability/Feature                | Service(s)           | Key Business Rules/Constraints                                       |
|----|--------------------------------------------|----------------------|---------------------------------------------------------------------|
| 1  | Submission creation & validation           | Submission           | Mutual exclusion of policy/claim #, format checks, NFR: <1s latency |
| 2  | Quote generation & comparison              | Quoting              | Valid active policies only, coverage rules, NFR: <1s latency        |
| 3  | Policy binding                            | Binding              | All required data validated; audit trail, NFR: <1s latency          |
| 4  | FNOL claims registration/management        | FNOL                 | Active policies, unique claim #, valid data, audit, PII masking     |
| 5  | Operational reporting & audit              | Reporting & Audit    | 7-year log retention, role-based access, 99.9% uptime, NFR          |

### 2.2 Non-Functional Requirement Quantification

| NFR        | Description                                                      | Value/Target                                |
|------------|------------------------------------------------------------------|---------------------------------------------|
| Latency    | Standard user actions (submissions, quoting, binding, FNOL ops)  | p95 < 1s                                    |
| Throughout | Quotations generated per minute                                  | ≥ 250                                      |
| Availability | Core portal uptime during business hours                       | ≥ 99.9%                                    |
| Audit      | Retention for audit logs/trails                                  | 7 years                                    |
| Security   | Authentication, PII masking, role-based access                   | Azure AD/B2C, Masked fields, RBAC           |
| Compliance | Regulatory alignment, region                                     | North America P&C, SOX, WCAG AA             |
| Cost       | Cloud spend (infra + 3rd party tooling)                          | ≤ $7,000/month (initial production ramp)    |

### 2.3 Business Rule Enforcement Table (Sampling)

| Rule Category           | Enforcement Location           | Mechanism                                |
|------------------------|--------------------------------|------------------------------------------|
| Mutual exclusion (entry) | Submission/FNOL, API Gateway  | API validation, shared library rule func |
| Policy # format         | Submission, API Gateway        | Regex + error response                   |
| Coverage allowed        | Quoting/Binding/FNOL           | Domain service filtering, schema checks  |
| Audit triggers          | All services                   | CQRS + event logging, distributed traces |
| Access control          | API Gateway, each service      | JWT, RBAC, claims                        |

---

## 3. Key Workflow Diagrams

### 3.1 Submission to Quote Flow

```mermaid
sequenceDiagram
    participant Broker
    participant Web as Portal UI
    participant API as API Gateway
    participant Sub as Submission Service
    participant Quote as Quoting Service
    participant Pg as PostgreSQL
    participant Cosmos as Cosmos DB
    Broker->>Web: Start submission
    Web->>API: POST /submissions
    API->>Sub: Validate & create
    Sub->>Cosmos: Store submission
    Sub-->>API: Submission success
    API-->>Web: Response
    Web->>API: POST /quotes
    API->>Quote: Generate quote
    Quote->>Cosmos: Read submission
    Quote->>Pg: Calculate pricing/rules
    Quote-->>API: Quote(s) + comparison
    API-->>Web: Present quote options
```

### 3.2 Policy Binding and FNOL Flow

```mermaid
sequenceDiagram
    participant Broker
    participant Web as Portal UI
    participant API as API Gateway
    participant Bind as Binding Service
    participant FNOL as FNOL Service
    participant Pg as PostgreSQL
    participant Cosmos as Cosmos DB
    Broker->>Web: Bind selected quote
    Web->>API: POST /bind
    API->>Bind: Validate/compliance
    Bind->>Pg: Update policy state
    Bind-->>API: Bind success
    API-->>Web: Show policy/binder
    Broker->>Web: Submit FNOL
    Web->>API: POST /fnol
    API->>FNOL: Validate, create claim
    FNOL->>Cosmos: Store FNOL
    FNOL->>Pg: Link to policy, assign adjuster
    FNOL-->>API: FNOL success
    API-->>Web: Show claim status
```

---

## 4. API & Data Model Design

### 4.1 Entity Definitions (Core)
| Entity      | Primary Attributes                                                                               | Storage        | Partition Key(s)         |
|-------------|--------------------------------------------------------------------------------------------------|----------------|--------------------------|
| Submission  | submissionId, customerId, propertyInfo, coverageRequest, status, createdAt                       | Cosmos DB      | customerId               |
| Policy      | policyId ('PR########'), status, coverage, effective/expiry dates, premium, brokerId, auditTrail | PostgreSQL     | policyId                 |
| Quote       | quoteId, submissionId, policyId, pricing, deductibles, term, coverageOptions                     | PostgreSQL     | policyId                 |
| FNOL Claim  | claimId (policyId+seq), lossType, lossDate, reportDate, amount, adjusterId, status               | Cosmos DB      | policyId                 |
| User        | userId, role, broker info, authData, activityLog                                                 | Azure AD/B2C   | userId                   |
| Audit Log   | action, actor, timestamp, affectedEntity, details                                                | PostgreSQL     | affectedEntity           |

### 4.2 Data Partitioning & Modeling
- Cosmos DB: Partition by high cardinality keys (customerId, policyId) for submissions, claims. Embed related FNOL details if claim volume is modest (<2MB doc), reference for high-update flows.
- PostgreSQL: Policies, quotes, audit logs use policyId (PK), support regulatory snapshots.
- Redis: Session and quote caching by userId, quoteId.

### 4.3 Integration & Consistency Patterns
- Submissions and FNOL claims use Cosmos DB with session consistency; quoted/rated policies use strong consistency in PostgreSQL.
- Change feed for Cosmos DB triggers quote calculation/event emission (CQRS).
- Async microservice integration using Azure Event Hubs (event sourced), Service Bus (command/query messages).
- All API endpoints defined with OpenAPI 3.0+, async FastAPI patterns.

### 4.4 API Sample (OpenAPI 3.0+)
- **Submission:** `POST /submissions` (payload: customer, property, coverage)
- **Quote:** `POST /quotes` (submissionId, coverageType), `GET /quotes/{id}`
- **Bind:** `POST /bind` (quoteId)
- **FNOL:** `POST /fnol` (policyId, claim details)
- **Reporting:** `GET /reports`, `GET /auditlogs`

---

## 5. Observability

### 5.1 Signals Table
| Component     | Metrics (SLIs)                | Logs          | Traces              | Alerts/Dashboards                    |
|---------------|-------------------------------|--------------|---------------------|--------------------------------------|
| Submission    | Submission latency, counts    | API           | Create/validate     | High error rate, slow response       |
| Quoting       | Quote latency, option counts  | Pricing calc  | Quote request flow  | Quote failure, latency breach        |
| Binding       | Bind latency, bind counts     | Status change | Bind request flow   | Bind failures, compliance breach     |
| FNOL          | Claim latency, error count    | Claim create  | FNOL event flow     | Invalid data, fraud indicators       |
| Reporting     | Report generation time        | Batch/Audit   | User activity flow  | Report error, unauthorized access    |
| API Gateway   | Request count, auth failures  | Auth events   | All API flows       | Auth failure, latencies, 5xx alerts  |

### 5.2 SLIs/SLOs
| Service     | SLI            | SLO                                       |
|-------------|---------------|--------------------------------------------|
| Submission  | Latency p95   | <1s (99% of requests)                      |
| Quoting     | Latency p95   | <1s (99% of requests)                      |
| Binding     | Success rate  | >99.5% of transactions                     |
| FNOL        | Latency p95   | <1s                                       |
| Reporting   | Uptime        | 99.9% during business hours                |
| API Gateway | Auth success  | 99.99% of attempts                         |

### 5.3 Alerts & Dashboards
- Azure Monitor/Prometheus dashboards per microservice: latency, errors, throughput, status.
- Alerts: 5xx errors, authentication failures, compliance trigger events, batch errors.

---

## 6. Scalability & Capacity

### 6.1 Scaling Table
| Component         | Scaling Mechanism               | Trigger/Limit                        | Est. Capacity          |
|-------------------|---------------------------------|--------------------------------------|------------------------|
| API Gateway       | Azure App Gateway autoscale     | CPU > 70%, reqs/sec > 200            | 1,500 reqs/min/node    |
| Submission Svc    | AKS+HPAV, min 2, max 10 pods    | Latency p95 > 1s, queue backlog > 100| 100 rps/pod            |
| Quoting Svc       | AKS+HPAV, min 2, max 10 pods    | Latency > 800ms, quote backlog > 20  | 150 rps/pod            |
| Binding Svc       | AKS, event-driven scale         | Policy binds > 250/hr                | 50 binds/min/pod       |
| FNOL Svc          | AKS, event-driven max 10 pods   | 1,000 FNOL/hr                        | 20 FNOL/min/pod        |
| Reporting Svc     | Azure Functions scale out       | Report jobs > 10/concurrent          | 3 jobs/min/instance    |
| Cosmos DB         | RU/s auto-scale 1K–50K          | RU usage > 70% capacity              | 10K ops/sec/50K RUs    |
| PostgreSQL        | vCore scale up/down             | CPU > 80%, >2K conns                 | 10K TPS @ 8 vCores     |
| Redis Cache       | Throughput scale                | Connections > 5K                     | 20K ops/sec/instance   |

### 6.2 Capacity Rationale
- Projection: ~1,000 brokers, each handling avg. 10 submissions/day, peak 250 concurrent brokers.
- Quotes: Peak 50 concurrent quote generations/sec.
- FNOL: Peak 500 claims/day, 2,000/wk (driven by event/catastrophe bursts).
- Storage: Cosmos DB/multi-model + PostgreSQL, initial dataset ≤ 5TB, 12mo.

---

## 7. Module Dependencies

### 7.1 Dependency Table
| Module                    | Depends On                  | Rationale                         |
|---------------------------|-----------------------------|------------------------------------|
| Submission Service        | API Gateway, Cosmos DB, Event Hub| Ingress, storage, event pub  |
| Quoting Service           | Submission Svc, PostgreSQL, Redis, Event Hub | Needs submissions, data, cache |
| Binding Service           | Quoting Svc, PostgreSQL, Event Hub | Binds generated quotes        |
| FNOL Service              | Binding Svc, Cosmos DB, PostgreSQL, Event Hub | Needs active policies, store claims |
| Reporting & Audit Service | All services, PostgreSQL    | Merges events, audits             |
| API Gateway               | Auth Svc, All backend       | Auth, routing                     |
| Observability Stack       | All services                | Metrics, logs, traces              |

### 7.2 Dependency Graph
```mermaid
flowchart TD
    gateway["API Gateway"] --> submission["Submission Service"]
    submission --> eventhub["Event Hub"]
    submission --> cosmos["Cosmos DB"]
    submission --> quoting["Quoting Service"]
    quoting --> redis["Redis Cache"]
    quoting --> pg["PostgreSQL"]
    quoting --> eventhub
    quoting --> binding["Binding Service"]
    binding --> pg
    binding --> eventhub
    binding --> fnol["FNOL Service"]
    fnol --> cosmos
    fnol --> pg
    fnol --> eventhub
    reporting["Reporting & Audit Service"] --> pg
    reporting --> eventhub
    reporting --> cosmos
    gateway --> auth["Identity Service"]
    all_services["All Services"] --> observ["Observability Stack"]
```

---

## 8. Architecture Decision Records

### ADR-001: Microservices & Domain Segregation
- **Status:** Adopted (2026-12-08)
- **Context:** Insurance broker workflow has distinct domains (submissions, quoting, binding, FNOL, reporting).
- **Decision:** Implement microservices per domain, event-driven integration via Azure Event Hub/Service Bus.
- **Options Considered:** Monolith, modular monolith, microservices.  
- **Rationale:** Scalability, clear boundaries, independent deployment.
- **Consequences:** Increased ops overhead, network complexity, flexibility for future expansion.

### ADR-002: Azure Managed Services
- **Status:** Adopted (2026-12-08)
- **Context:** Need for resilient, compliant, auditable platform.
- **Decision:** Use Azure-managed PaaS/services for API, data, cache, messaging, auth, monitoring.
- **Options Considered:** AWS, GCP, self-hosted Kubernetes.  
- **Rationale:** Compliance controls, cost, managed infra.
- **Consequences:** Azure dependency, streamlined operations.

### ADR-003: Data Storage & Partitioning
- **Status:** Adopted (2026-12-08)
- **Context:** Mixed data types: structured (policy, quote), semi-structured (submission, FNOL), high-update/low-latency flows.
- **Decision:** Use Cosmos DB for submissions/FNOL (partition by customerId/policyId), PostgreSQL for policies, quoting, auditing.
- **Options Considered:** Single DB, dual storage, NoSQL only.
- **Rationale:** Separates batch, event, and transactional workloads. Cosmos DB enables scalable claims/events, PostgreSQL enables compliance POVs.
- **Consequences:** Integration complexity, capacity planning needed.

### ADR-004: Security & Identity
- **Status:** Adopted (2026-12-08)
- **Context:** Need for role-based broker/handler access, PII protections, compliance.
- **Decision:** Azure AD/B2C, Key Vault, RBAC, Zero Trust principles. API Gateway for central ingress and security.
- **Options Considered:** Custom auth, OpenID connect, 3rd-party IAM.
- **Rationale:** Regulatory compliance, Azure integration.
- **Consequences:** Must ensure all APIs use required JWT, bolster defense-in-depth.

### ADR-005: Observability Strategy
- **Status:** Adopted (2026-12-08)
- **Context:** Auditable, traceable workflows, NFR compliance, operational monitoring.
- **Decision:** OpenTelemetry, Azure Monitor, Prometheus; distributed traces, service-level metrics; error/latency alerting.
- **Options Considered:** Custom logs, only Application Insights, 3rd-party tools.
- **Rationale:** Vendor-agnostic tracing, regulatory reporting. Dashboards integrate real-time and batch KPIs.
- **Consequences:** Must train on tracing patterns, possible multiple tools.

---

## 9. Appendix: References & Trace
- Traceability: All requirements mapped to BRD v1.0 (2026-12-08), business rules enforced as coded.
- Upstream: "Property & Casualty Insurance Broker Portal BRD v1.0" (BA-dynamic-agent/BRD.md).
- Tech Stack: Azure (managed), FastAPI/OpenAPI, Cosmos DB, PostgreSQL, Redis, Event Hubs, Terraform, GitHub Actions, OpenTelemetry, Zero Trust.

---
