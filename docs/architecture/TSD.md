# Technical System Design (TSD) – URL Shortener Application

## 1. Introduction & Scope

This Technical System Design specifies the production-ready architecture for a URL Shortener Application as defined in the BRD. It covers architectural overview, API/service contracts, data model, analytics, scalability, module dependencies, and major architecture decisions. The design targets Azure cloud by default, and adheres to non-functional and security requirements specified in the upstream BRD.

### Project Scope
- Shorten and manage URLs (anonymous and registered users)
- Redirect short URLs to original targets
- Basic usage analytics
- Optional user dashboard/management
- Rate limiting, blacklist enforcement
- Operates with high reliability and low latency

### Document Structure
1. Introduction & Scope
2. System Overview and Architecture
3. API & Service Layer
4. Data Model and Storage
5. Analytics & Observability
6. Scalability & Capacity
7. Module Dependencies
8. Architecture Decision Records (ADRs)

---

## 2. System Overview and Architecture

### Overview
The URL Shortener provides public and authenticated APIs, a web UI, tracking, and admin features. Core operations are: creating a shortlink, redirecting, capturing stats, managing owned links. Abuse controls (rate-limit, blacklist) are enforced at API and redirect layers. 

### Major Architectural Components
- **API Gateway & FastAPI App** – Processes URL shortening, redirection, user/dashboard operations. Implements OpenAPI 3.0 endpoints.
- **Web UI** – Responsive React or similar SPA hosted in Azure Static Web Apps. Communicates with API using JWT for authentication.
- **Data Services**:
    - Cosmos DB (NoSQL): Link/alias mapping, aggregate stats, blacklist.
    - PostgreSQL: User account data, session store, audit logs.
    - Redis: Rate limiting and short-term caches.
- **Analytics Pipeline**: Access logs/events published to Azure Event Hubs, aggregated for dashboards/alerts.
- **Observability**: Azure Monitor, Prometheus/OpenTelemetry for metrics, traces, structured logs. Dashboards configured for core SLOs (e.g., redirect latency, 99.5% uptime, event ingestion lag).

### Key Assumptions
- User registration is optional; link management features require sign-in.
- Service is public-facing; security controls (rate limiting, blacklists, HTTPS enforced) are mandatory.
- System supports at least 10,000 URLs and 1M monthly accesses. 
- Capacity targets are suitable for MVP and initial production.

### Architecture Diagram

```mermaid
flowchart TD
  subgraph web["User Devices (Browser, API Client)"]
    app["Web UI (SPA)"]
    api_client["API Client"]
  end

  subgraph azure["Azure Cloud"]
    apigw["API Gateway (APIM)"]
    fastapi["FastAPI Service"]
    redis["Redis Cache / Rate Limiting"]
    cosmos["Cosmos DB (Links, Stats, Blacklist)"]
    pg["PostgreSQL (User Accounts, Audit)"]
    eventhubs["Event Hubs (Analytics Events)"]
    monitor["Azure Monitor & Prometheus"]
    staticweb["Static Web Hosting (UI)"]
  end

  app -- "HTTPS/REST" --> apigw
  api_client -- "HTTPS/REST" --> apigw
  apigw -- "URL ops, Login, Mgmt" --> fastapi
  apigw -- "Static Web (UI)" --> staticweb
  fastapi -- "Shortlink, Redirect" --> cosmos
  fastapi -- "User Ops" --> pg
  fastapi -- "Blacklist" --> cosmos
  fastapi -- "Rate Limit" --> redis
  fastapi -- "Emit Analytics" --> eventhubs
  eventhubs -- "Ingest/Query" --> monitor
  fastapi -- "Metrics/Logs/Traces" --> monitor
```

---

## 3. API & Service Layer

### 3.1 Public API Endpoints (FastAPI, OpenAPI 3.0)
- `POST /api/shorten` : Create a new short URL
  - Auth: optional (required for later management)
  - Input: { original_url, custom_alias?, expiration? }
  - Output: { short_url, expires_at }
  - Validates URL, blacklist, rate limit

- `GET /{alias}` : Redirect to original URL, record access analytics
  - No auth required
  - Handles expired/disabled/blacklisted links

- `GET /api/analytics/{alias}` : View access stats
  - Auth: required for management; admin/global analytics access
  - Output: { total_clicks, last_access, referrer_counts, expires_at }

- `DELETE /api/shorten/{alias}` : Delete (or deactivate) owned shortlink
  - Auth required

- `GET /api/user/urls` : List user’s URLs
  - Auth required

### 3.2 Authentication & Security
- JWT auth (Azure AD B2C/Identity, or managed auth provider)
- Rate limiting (Redis):
  - Shortlink creation: max 20/min per IP/account
  - Redirect: max 100/min per IP
  - Configurable
- Blacklist enforcement at creation & redirect time
- HTTPS/Mandatory secure cookies (RBAC for dashboard)

### 3.3 Service Integration
- API Gateway routes to FastAPI app (managed, scales out)
- Static Web hosting for UI; API under /api/
- Events/metrics on each access, user operation, security event (OpenTelemetry)
- User password storage: hashed+salted (if self-hosted); external identity preferred

---

## 4. Data Model and Storage

### 4.1 Cosmos DB (NoSQL)
- Shortlink Collection:
  - Partition key: alias[6+]
  - Fields: alias, original_url, owner_user_id?, created_at, expires_at, status, click_count, referrer_counts (map), last_access_at
  - Indexing: alias (PK, unique), owner_user_id, created_at
  - RU calculation: ~1 read (redirect), 1 write (create), aggregates per link
  - Consistency: Session
  - Blacklist Collection: blocked_domain, added_by, added_at

- Data Size Estimate: 
  - 10,000 links x (~0.5kb/rec) = ~5MB data, easily fits; scale-out is linear
  - Avoids hot partitions via random alias & partitioned owners

### 4.2 PostgreSQL
- Users: user_id (UUID), email, password_hash, created_at, last_login
- Sessions: session_id, user_id, issued_at, expired_at
- Audit Log (optional): user_id, action, target_alias, ts, ip (admin/audit only)

### 4.3 Redis
- Stores IP/account rate limit buckets
- Short cache for exists checks and hot/redirect lookups

### 4.4 Analytics Pipeline
- Events: { alias, event_type, timestamp, referrer, user_id? }
- Published to Event Hubs (batch)
- Aggregated for dashboard (Cosmos DB aggregate updates, no PII)

### 4.5 Blacklist
- Real-time check during shortlink creation AND redirect
- Managed via Cosmos DB with admin API to update

---

## 5. Analytics & Observability

### Signals Table
| Signal                | Type      | Component              | Collection         | SLI/SLO Target                | Alert Trigger                |
|-----------------------|-----------|------------------------|--------------------|-------------------------------|------------------------------|
| Redirect Latency      | Metric    | FastAPI, APIGW         | OpenTelemetry      | < 250ms avg, p99 < 500ms      | p99 latency > 500ms 10min    |
| Redirect Fail Rate    | Metric    | FastAPI                | OpenTelemetry      | < 0.05% failed redirects      | Failure rate > 0.1% 10min    |
| Link Create Success   | Metric    | FastAPI                | Prometheus         | > 99% success rate            | Success rate < 95% 30min     |
| API Rate Limit Hits   | Metric    | Redis                  | Prometheus         | < 1% requests limited         | Spike > 10 hits/min          |
| Shortlink Access      | Event     | Event Hubs, Cosmos DB  | Azure Monitor      | Track total/unique accesses   | No alerts (dashboard only)   |
| Blacklist Block       | Event     | Cosmos DB              | Azure Monitor      | Monitor blocked domains/links | No alerts                    |
| DB RU Consumption     | Metric    | Cosmos DB, Redis, PG   | Azure Monitor      | < 80% RU provisioned          | > 95% RU for 10min           |
| System Uptime         | Metric    | All services           | Azure Monitor      | >= 99.5% uptime               | Downtime > 2min              |

### Dashboards
- Redirect latency, failure rates, create success, user activity, blacklist blocks, RU usage.

### SLI/SLOs (per NFRs)
- Redirect avg latency < 250ms
- >=99.5% all-system uptime
- DB RU usage < 80% provisioned
- No PII in analytics

---

## 6. Scalability & Capacity

### Scaling Table
| Component            | Scaling Trigger    | Max Capacity               | Scale-out Method    |
|---------------------|-------------------|----------------------------|---------------------|
| API Gateway         | CPU > 70%/latency | Azure APIM autoscale       | Add instances       |
| FastAPI Service     | CPU > 70%/latency | 50k requests/min           | Azure Container Apps|
| Cosmos DB           | RU > 80% provision | 100k link mappings         | Horizontal shards   |
| PostgreSQL          | Connections > 500 | 10k+ users                 | Azure SQL scale-up  |
| Redis               | Memory > 80%      | 10k+ active buckets        | Azure Redis scaleout|
| Event Hubs          | Lag >5s           | 1M events/month            | Add partitions      |
| Static Web Hosting  | Traffic > 1000 concurrent | 100k unique/month  | Azure scale-out     |

### Capacity Estimates
- 10,000 URLs, 1M accesses/month
- API: 30 req/sec peak (shorten), 300 req/sec peak (redirect)
- DB RU: provisioned for 500 RU/s (redirect), burst to 1000
- Redis: rate limit for 10k IP; <1GB RAM

---

## 7. Module Dependencies

### Dependency Matrix
| Module          | Depends On       | Purpose                      |
|-----------------|------------------|------------------------------|
| FastAPI         | APIGW, Cosmos, PG, Redis, EventHubs | Core service logic   |
| APIGW           | FastAPI, StaticWeb| Request routing, auth        |
| Web UI          | APIGW            | Dashboard, link creation     |
| EventHubs       | FastAPI          | Analytics events ingestion   |
| Cosmos DB       | FastAPI, EventHubs| Link storage/aggregation     |
| PG              | FastAPI          | User/account/audit           |
| Redis           | FastAPI          | Rate limit/cache             |
| Azure Monitor   | FastAPI, EventHubs, Cosmos, PG | Observability     |

### Mermaid Dependency Diagram

```mermaid
flowchart TD
  fastapi["FastAPI"] --> apigw["API Gateway"]
  fastapi --> cosmos["Cosmos DB"]
  fastapi --> pg["PostgreSQL"]
  fastapi --> redis["Redis"]
  fastapi --> eventhubs["EventHubs"]
  fastapi --> monitor["Azure Monitor"]
  apigw --> staticweb["Static Web Hosting"]
  webui["Web UI"] --> apigw
  eventhubs --> monitor
  cosmos --> monitor
  pg --> monitor
  redis --> monitor
```

---

## 8. Architecture Decision Records (ADR)

### ADR-001: Cloud Platform & Managed Services
- **Status:** Accepted
- **Date:** 2026-12-28
- **Context:** Requirement for scalability, reliability, ease of operation. Azure provides built-in managed services for DB, hosting, analytics, security.
- **Decision:** Use Azure (APIM, Cosmos, PostgreSQL, Redis, Event Hubs, Azure Monitor, Static Web Apps).
- **Options Considered:** AWS, GCP, on-premises. Azure preferred for seamless integration and lower operational overhead.
- **Consequences:** Fast provisioning, integrated security, limits lock-in risk due to standard APIs.

### ADR-002: NoSQL for Link Mapping (Cosmos DB)
- **Status:** Accepted
- **Date:** 2026-12-28
- **Context:** High-frequency reads, simple mapping, aggregate stats. Writes are infrequent but reads are latency-critical.
- **Decision:** Cosmos DB NoSQL for shortlink and stats mapping; PostgreSQL for accounts.
- **Options:** Pure SQL, Redis-only, file-based. Cosmos is optimal for partitioning, horizontal scaling, and event-driven aggregates.
- **Consequences:** RU-based scaling, risk of hot partition mitigated by random aliasing.

### ADR-003: API Gateway & FastAPI (OpenAPI 3.0)
- **Status:** Accepted
- **Date:** 2026-12-28
- **Context:** Must expose RESTful endpoints to web and mobile, enforce security, and scale. OpenAPI brings strong tooling and async support.
- **Decision:** FastAPI for async REST API, Azure APIM for gateway/routing.
- **Options:** Express.js, Flask, Spring Boot. FastAPI chosen for async, OpenAPI schema, scalability.
- **Consequences:** Enables rapid development, high concurrency, strong API documentation.

### ADR-004: Authentication & User Management
- **Status:** Accepted
- **Date:** 2026-12-28
- **Context:** Optional registration, strong password storage, RBAC for dashboards.
- **Decision:** JWT/managed identity, hashed+salted passwords, admin/account roles.
- **Options:** OAuth2, basic auth, OpenID only. JWT chosen for simplicity and integration.
- **Consequences:** Supports future OAuth expansion, RBAC compliance.

### ADR-005: Analytics Pipeline (Event Hubs, Monitor)
- **Status:** Accepted
- **Date:** 2026-12-28
- **Context:** Need to capture stats (clicks, referrers) and provide SLO monitoring.
- **Decision:** Use Event Hubs for event ingestion, Monitor for SLI/SLOs, dashboards, alerting.
- **Options:** Batch writes to DB, direct logs, full DataDog. Azure Monitor enables integrated dashboards.
- **Consequences:** Easy scaling, flexible alerting, supports future deep analytics.

### ADR-006: Abuse Prevention (Rate Limit/Blacklist)
- **Status:** Accepted
- **Date:** 2026-12-28
- **Context:** Prevent spam/abuse, comply with security requirements.
- **Decision:** Redis for rate limit buckets, Cosmos DB for blacklist.
- **Options:** API-only blocking, custom rules. Redis is fast and reliable.
- **Consequences:** Mitigates DoS, ensures legitimate traffic, admin controls.

### ADR-007: Scaling & Cost Controls
- **Status:** Accepted
- **Date:** 2026-12-28
- **Context:** MVP needs cost-effective scale, with low operational overhead.
- **Decision:** Use Azure managed scaling (APIM, Cosmos, Event Hubs, Static Web Apps).
- **Options:** Manual scale, serverless, unscalable VM. Managed scaling delivers reliability.
- **Consequences:** Predictable costs, surge accommodation, limited manual ops.


---
