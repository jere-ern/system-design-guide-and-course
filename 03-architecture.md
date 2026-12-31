# Architecture patterns

## Architecture layers

```mermaid
flowchart TB
    C[Clients] --> E[Edge: DNS, CDN, WAF, load balancer]
    E --> G[API gateway]
    G --> A[Application services]
    A --> D[Databases and object storage]
    A --> Q[Queues and streams]
    Q --> W[Workers]
    A --> O[Observability and audit]
    W --> D
```

## Monolith

Use a modular monolith when:

- The team is small.
- Domains are not yet well understood.
- Transactional consistency is important.
- Deployment infrastructure is limited.
- A new product is being validated.

Advantages include simple deployment, debugging, transactions, and operational overhead. A monolith becomes problematic when build/deploy coupling or one resource bottleneck affects all modules.

## Microservices

Use services when an independent boundary has a real scaling, ownership, lifecycle, or release benefit.

Each service needs:

- One owner.
- Explicit API and data contract.
- Independent deployability.
- Resource limits.
- Health, metrics, tracing, and logs.
- Retry and timeout policy.
- Failure isolation.
- A data migration and deletion plan.

Do not share an operational database as a hidden integration contract.

## N-tier architecture

A common breakdown is:

- Presentation.
- API/application.
- Domain/application logic.
- Data access.
- Data stores.

The purpose is separation of responsibilities, not a requirement to deploy each tier to a separate service.

## Event-driven architecture

Use events when the producer should not wait for downstream work or when several independent consumers react to the same fact.

Define:

- Event type and schema.
- Ordering expectations.
- Delivery guarantees.
- Retention and replay.
- Duplicate handling.
- Poison-message handling.
- Privacy and access controls.

At-most-once is simplest and can lose work. At-least-once preserves work but requires idempotent consumers. Exactly-once is usually a system-specific combination of deduplication and transactional boundaries, not a broker guarantee alone.

## Event sourcing and CQRS

**Event sourcing** stores domain changes as an append-only event history. It is useful for audit, replay, and temporal queries but adds schema evolution and snapshot complexity.

**CQRS** separates writes from reads, often because models, consistency, or scale differ. It is risky when every aggregate uses both models and queries require synchronized state.

```mermaid
flowchart LR
    API --> C[Command]
    C --> ES[(Event Store)]
    ES --> P[Projection Worker]
    P --> R[(Read Model)]
    Q[Query] --> R
```

Use these patterns when the domain has a clear benefit. Do not adopt them for a basic CRUD application.

## API gateway

An API gateway can provide:

- Routing.
- Authentication.
- Rate limits.
- Request transformation.
- Protocol translation.
- Quota tracking.
- Trace propagation.

It should not become a place for all business logic. Centralizing every policy can turn the gateway into an availability bottleneck.

## Communication choices

| Need | Prefer |
|---|---|
| Request/response | REST or gRPC |
| Strong schema and low latency | gRPC |
| Browser compatibility and broad ecosystem | REST/HTTP |
| Flexible client queries | GraphQL, only if caching and authorization are designed |
| Server push to browser | SSE or WebSockets |
| Durable task execution | Queue |
| Fan-out to many consumers | Pub/sub or log-based stream |
| Infrequent independent workload | Scheduled batch |

## Resilience patterns

### Circuit breaker

Stop calling a failing dependency temporarily and allow a partial retry budget. Test half-open and reset behavior.

### Bulkhead

Allocate separate pools, workers, or quotas so one tenant or dependency cannot consume all resources.

### Timeouts and retries

- Set connection and response deadlines.
- Retry only retryable failures.
- Use exponential backoff and jitter.
- Cap total retry duration.
- Make writes idempotent.
- Never retry inside every layer blindly.

### Rate limiting

Use limits at multiple levels: edge, user, tenant, API, and service. Define overload behavior and expose retry information.
