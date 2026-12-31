# Databases and data

## Data model first

Before choosing a database:

1. Identify entities and ownership.
2. Identify one-to-one, one-to-many, and many-to-many relationships.
3. Map read and write patterns.
4. Define update frequency and cardinality.
5. Choose consistency requirements.
6. Define retention and deletion.
7. Estimate growth and hotspot risk.

Normalization reduces duplication and write anomalies. Denormalization reduces joins and read latency but creates synchronization responsibilities.

## SQL

SQL databases are strong choices for:

- Transactions across related records.
- Complex queries.
- Referential integrity.
- Mature tooling.
- Ad hoc reporting.

Planning notes:

- Add indexes only after examining query plans.
- Composite indexes follow query filter and sort patterns.
- Avoid accidentally creating large write-amplification.
- Partition large tables with measurable benefit.
- Archive cold data explicitly.

## NoSQL

NoSQL is not one data model. Choose from:

| Model | Good at | Watch for |
|---|---|---|
| Key-value | Caching, sessions, lookup | Limited query capability |
| Document | Flexible hierarchical records | Index and query-plan discipline |
| Wide-column | High-write and large-scale time-series | Modeling around partition keys and access paths |
| Graph | Highly connected relationships | Operational complexity and traversal growth |
| Search | Full-text and faceted queries | Index lag and secondary-data consistency |
| Timeseries | Metrics and event history | Cardinality and retention |

The same service can use polyglot persistence. Avoid a second store unless synchronization and failure behavior are explicitly designed.

## Consistency models

| Model | Meaning |
|---|---|
| Strong | Reads observe an agreed latest committed state |
| Sequential | Operations appear in a consistent order |
| Causal | Related operations retain their order |
| Eventual | Replicas converge if writes stop |
| Weak | No general guarantee about convergence timing |

CAP is a high-level trade-off view during a network partition. In practice, document:

- Read and write quorum.
- Partition behavior.
- Failover mode.
- Conflict resolution.
- Recovery behavior.
- Time to catch up.

PACELC extends the discussion: even without a partition, latency and consistency may trade off.

## ACID and BASE

ACID transactions are useful inside a clear consistency boundary. BASE systems accept more flexible consistency to improve availability or scale.

Distributed transaction alternatives include:

- Sagas with compensations.
- Outbox/inbox patterns.
- Idempotent message handling.
- Change data capture.
- Service-specific reconciliation jobs.

There is no distributed transaction that makes ambiguous human or financial actions disappear. Recovery and compensation rules belong in the domain model.

## Replication

### Primary/replica

One primary accepts writes; replicas serve reads or take over after failover. Consider:

- Replication lag.
- Read-after-write behavior.
- Read routing.
- Split-brain protection.
- Promotion and rejoin.

### Multi-primary

Multiple primaries can improve locality or availability. They require conflict resolution and usually impose application constraints.

## Sharding

Shard only when a measurable data or throughput limit requires it.

Choose a shard key by:

- Cardinality.
- Distribution.
- Query routing.
- Growth.
- Hotspot risk.
- Cross-shard operations.

Hash partitioning improves distribution. Range partitioning improves ordered reads and range operations. Consistent hashing reduces remapping when a node pool changes.

Never choose a shard key only because it is unique. Customer, tenant, region, or time may be poor keys if traffic concentrates.

## Indexes

For every table or collection:

- Match indexes to real access patterns.
- Include sort and range fields deliberately.
- Review write cost.
- Monitor index size and bloat.
- Avoid large “catch-all” indexes.
- Test query plans with realistic data.

## Large objects

Store large blobs in object storage:

```mermaid
flowchart LR
    C[Client] -->|upload metadata| A[Application]
    A -->|presigned URL| C
    C -->|direct upload| O[(Object Storage)]
    O -->|event| Q[Queue]
    Q --> W[Worker]
    W --> D[(Metadata Database)]
```

Database rows should store identifiers, ownership, checksums, content type, lifecycle state, and relationships, not the object itself.
