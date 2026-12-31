# Foundations

## 1. Clarify the problem

Write down:

- **Users and actors:** people, services, bots, partners.
- **Operations:** reads, writes, searches, uploads, scheduled jobs.
- **Data:** entities, schema, ownership, retention, and deletion.
- **Scale:** peak QPS, concurrency, message count, throughput, and data volume.
- **Latency:** per operation and tail targets, usually p50/p95/p99.
- **Availability:** allowed downtime, regional scope, and recovery objectives.
- **Consistency:** what must be current and what may be stale.
- **Security:** authentication, authorization, privacy, tenant isolation, and audit.
- **Cost:** reasonable budget and cost boundaries.

Do not begin with “microservices,” “Kafka,” or “sharding.” They are answers, not requirements.

## 2. Estimate before designing

A useful back-of-the-envelope estimate includes:

1. Daily active users.
2. Actions per user per day.
3. Read/write ratio.
4. Peak factor over average traffic.
5. Average and maximum item size.
6. Storage growth over 1, 3, and 5 years.
7. Hot-key and fan-out distribution.
8. Bandwidth from writes and outbound reads.
9. Replication and backup multipliers.

Example:

```text
10 million daily users
10 actions/user/day         = 100 million operations/day
10% writes                  = 10 million writes/day
20% peak factor             = 116 writes/second average, ~1,200/second peak
1 KB average write          = ~10 GB/day before replication
```

Add replicas, metadata, indexes, temporary data, audit logs, and retention before selecting a database size.

## 3. Use the right performance vocabulary

| Term | Meaning | Design question |
|---|---|---|
| Latency | Time for one operation | Is p99 acceptable for the user? |
| Throughput | Operations or bytes per time | How much can the system sustain? |
| Bandwidth | Data volume per time | Do networks or disks become the limit? |
| Scalability | Behavior as load grows | Does it scale linearly or by a smaller fraction? |
| Availability | Readiness over time | What failures are tolerated? |
| Reliability | Correct operation over time | Does recovery preserve or lose data? |
| Durability | Data surviving failures | Is a write acknowledged only after durable storage? |
| Consistency | Agreement about data state | What is stale, and for how long? |

Throughput can improve while latency worsens. Availability can improve by reducing correctness guarantees.

## 4. Model services from boundaries

Good boundaries are based on:

- Ownership of data.
- Independent deployment needs.
- Different scaling behavior.
- Different failure domains.
- Team and organizational ownership.
- Stable domain interfaces.

Avoid splitting at every class or endpoint. A monolith with clear modules is often simpler and safer than premature distributed components.

## 5. Network fundamentals

### DNS

DNS separates a stable name from an address. Use short TTLs only when rapid changes are operationally required. DNS caching means a “quick failover” may not affect every client immediately.

### HTTP

- HTTPS protects transport, but it does not secure application authorization.
- Long-lived connections can reduce overhead.
- Cache-safe GET operations may reduce load.
- Timeouts, retries, and circuit breakers must exist together.

### TCP and UDP

TCP provides ordered, reliable delivery. UDP has lower overhead but the application must handle loss and ordering. Use UDP or UDP-based protocols for suitable real-time workloads, not merely for “speed.”

### Load balancing

Choose among:

- DNS-based routing.
- Layer 4 load balancing.
- Layer 7 routing.
- Active-passive failover.
- Active-active regional service.

Use health checks that represent real readiness, not just process liveness. Preserve client IP or tenant routing only when required and documented.

## 6. API contracts

An API should define:

- Authentication and authorization.
- Stable resource and operation names.
- Validation and error formats.
- Pagination and filtering.
- Idempotency and replay behavior.
- Rate limits.
- Timeouts and versioning.
- Backward compatibility.
- Audit and privacy requirements.

Prefer `202 Accepted` for work that is explicitly asynchronous, and include an operation ID. Every retryable write needs an idempotency strategy.

## 7. Data flow and sequence

For each important operation, identify:

1. Entry point.
2. Authentication and authorization.
3. Validation.
4. Read dependencies.
5. State changes.
6. Messages emitted.
7. Response and acknowledgement.
8. Compensation or retry.
9. Audit and observability.

Write the happy path and at least two failure paths: dependency timeout and partial commit.
