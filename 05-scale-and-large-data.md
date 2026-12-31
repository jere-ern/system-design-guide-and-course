# Scale and large-data handling

## First identify the bottleneck

Collect CPU, memory, disk, network, queue age, connection pool, lock, and cache metrics. A system can be “database-bound” only after those measurements narrow it down.

## Caching

Cache:

- Expensive repeated reads.
- Stable reference data.
- Computed aggregates.
- Frequently requested content.
- Fragmented or expensive joins.

Do not cache everything equally. Classify data by:

- Reuse.
- Size.
- TTL.
- Update frequency.
- Staleness tolerance.
- Privacy.

### Cache patterns

| Pattern | Behavior | Main concern |
|---|---|---|
| Cache-aside | App checks cache, then datastore | Thundering herd and stampede |
| Read-through | Library/data layer reads store | Cache availability |
| Write-through | Write updates cache and store | Write latency |
| Write-back | Write cache first, store later | Crash durability |
| Refresh-ahead | Refresh before expiry | Wasted refresh work |

For cache stampedes, use request coalescing, staggered TTL, background refresh, or locking. Set TTL based on stale-data tolerance, not convenience.

## CDN

A CDN is effective for:

- Static files.
- Public media.
- Repeated API responses that are safe to cache.
- Regional traffic reduction.

Plan cache keys, invalidation, signed URLs, privacy, and failure behavior. A CDN is not a database or secret vault.

## Asynchronous work

Use queues and streams for:

- Long-running jobs.
- Burst smoothing.
- Retryable work.
- Fan-out processing.
- Independent batch and stream pipelines.

The queue is one component of a state machine. Persist task status, owner, attempt count, deadline, and result.

## Back pressure

Prevent a fast producer from overwhelming a slower consumer.

Use:

- Bounded queues.
- Rejection or overload response.
- Leaky-bucket or token-bucket limits.
- Consumer concurrency limits.
- Batch size limits.
- Circuit breakers.
- Explicit retry and dead-letter policies.

A 429 or 503 response is better than silent latency growth and memory exhaustion.

## Batch and stream processing

| Batch | Stream |
|---|---|
| Complete data windows | Continuous events |
| Easier replay and recalculation | Lower event-to-result latency |
| Higher end-to-end delay | More ordering and state complexity |
| Good for reports and training | Good for alerts and real-time views |

A useful architecture can combine both: a stream creates near-real-time state, and a batch pipeline creates corrections or historical reports.

## Partitioning and scaling

Partition only around an access pattern:

- Time for logs or metrics.
- Tenant or customer for isolation.
- Region for locality.
- Hash for distribution.
- Event key for ordered processing.

Check:

- Hot partitions.
- Rebalancing cost.
- Cross-partition queries.
- Ordering and replay.
- Late events.
- Duplicates.

## Scaling stateful systems

Prefer stateless application instances. Keep state in:

- A database.
- A cache.
- A durable object store.
- A stream or queue.

If a system is stateful, define ownership and replication. Sticky sessions are often a migration aid, not a scalable state architecture.

## Large-data pipeline

```mermaid
flowchart LR
    S[Sources] --> I[Ingestion]
    I --> B[Raw immutable data]
    B --> P[Batch and stream processing]
    P --> F[Feature or aggregate store]
    P --> W[Warehouse]
    F --> A[Serving APIs]
    W --> X[Analytics]
    P --> Q[Quality checks]
```

Add:

- Schema evolution.
- Late and duplicate handling.
- Exactly-once or deduplication boundaries.
- Lineage.
- Data-quality checks.
- Retention.
- Tenant and privacy controls.

## Consistent hashing

Consistent hashing limits data movement when nodes are added or removed. Virtual nodes improve distribution but add operational metadata. Always test real key distributions and hot-key behavior.

## Capacity checklist

- Peak traffic.
- Headroom for node loss.
- Regional failover capacity.
- Queue drain time.
- Replication bandwidth.
- Backup restore duration.
- Index rebuild duration.
- Hot partition behavior.
- Cost at maximum sustained and burst load.
