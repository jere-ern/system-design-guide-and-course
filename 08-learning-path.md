# Learning path

## Repeatable interview method

### 1. Requirements

Ask about:

- Scope.
- Read/write operations.
- User scale.
- Latency.
- Availability.
- Consistency.
- Security.
- Storage and retention.

### 2. Capacity estimation

Produce:

- QPS.
- Peak factor.
- Data rate.
- Storage estimate.
- Network and cache size.

Round numbers are acceptable. State assumptions.

### 3. Data model

Identify:

- Entities.
- Relationships.
- Query patterns.
- Update patterns.
- Partition key.
- Source of truth.

### 4. High-level architecture

Draw:

- Entry.
- Services.
- Data stores.
- Cache.
- Queue.
- Worker.
- External systems.

Explain each component's purpose.

### 5. Deep dive

Choose one or two of:

- Database scaling.
- Partitioning.
- Consistency.
- Message ordering.
- Caching.
- Rate limiting.
- Search.
- File storage.
- Failure recovery.

### 6. Resilience

Cover:

- Timeouts.
- Retries.
- Circuit breakers.
- Back pressure.
- Replication.
- Failover.
- Backups.
- Observability.

### 7. Security and operations

Cover:

- Authentication.
- Authorization.
- Encryption.
- Secrets.
- Audit.
- Tenant isolation.
- RTO/RPO.

## Design prompt template

```text
Goal:

Functional requirements:

Non-functional requirements:

Users / tenants:

Scale assumptions:

SLI / SLO:

Entities:

Core operations:

Consistency requirements:

Architecture:

Request flow:

Write flow:

Data model:

Partition and replication:

Caching:

Asynchronous work:

Failure modes:

Security:

Observability:

Cost and capacity:

Open trade-offs:
```

## 12-week plan

| Week | Focus | Output |
|---|---|---|
| 1 | Requirements and estimation | One estimate sheet |
| 2 | DNS, HTTP, TCP, load balancing | Network diagram |
| 3 | API design and caching | Cache decision table |
| 4 | SQL and data modeling | Schema and query plan |
| 5 | Replication and consistency | Failure-flow exercise |
| 6 | Sharding and NoSQL | Partition analysis |
| 7 | Microservices and messaging | Event contract |
| 8 | Resilience and observability | Runbook and alert list |
| 9 | Security and multi-tenancy | Threat model |
| 10 | URL shortener or pastebin | Full design |
| 11 | Messaging or notification system | Failure and retry design |
| 12 | High-scale social or geolocation system | Full walkthrough |

## Practice order

Start easy:

1. URL shortener.
2. Pastebin.
3. Rate limiter.
4. Distributed cache.

Then medium:

1. WhatsApp.
2. Notification service.
3. Ticket booking.
4. Feed or social timeline.

Finish with hard:

1. Google Maps.
2. Uber.
3. Distributed object storage.
4. Real-time collaboration.

## Evaluation checklist

A strong design is:

- Explicit about assumptions.
- Quantitative about scale.
- Honest about consistency.
- Clear about the source of truth.
- Resilient to partial failure.
- Secure by default.
- Observable and operable.
- Cost-aware.
- Simpler than the alternatives.
- Testable with measurable criteria.
