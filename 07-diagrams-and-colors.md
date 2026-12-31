# Diagrams and visual colors

## Purpose

An architecture diagram should answer:

- Which components exist.
- How data and requests flow.
- Where trust and ownership boundaries exist.
- What is regional or replicated.
- What can fail independently.
- Which system is the source of truth.

Do not use color to communicate meaning that is not in a legend.

## Accessible palette

The palette below is inspired by common WCAG-oriented contrast practice and is suitable for light-background diagrams.

| Role | Color | Hex | Use |
|---|---|---|---|
| Client | Blue | `#2563EB` | User, browser, mobile, partner |
| Edge | Cyan | `#0891B2` | CDN, DNS, load balancer, gateway |
| Service | Indigo | `#4F46E5` | Application and domain services |
| Data | Green | `#15803D` | Databases, object storage, caches |
| Messaging | Orange | `#C2410C` | Queues, streams, event buses |
| Failure | Red | `#B91C1C` | Critical errors, no-SPOF concerns |
| Observability | Gray | `#475569` | Metrics, logs, traces |
| External | Purple | `#7E22CE` | Third-party or untrusted systems |
| Neutral border | Slate | `#334155` | Standard boundaries |
| Surface | White | `#FFFFFF` | Diagram background |

For dark themes, increase text contrast and test with a grayscale preview. Never rely on red/green alone.

## Mermaid conventions

This guide uses:

- Rectangles for services.
- Cylinders for databases.
- Queue-shaped or hexagonal nodes for messaging.
- Solid arrows for synchronous calls.
- Dashed arrows for asynchronous events or replication.
- Subgraphs for regions, trust zones, or teams.

```mermaid
flowchart LR
    C[Client] -->|HTTPS| G[API Gateway]
    G -->|JWT| A[Application]
    A -->|sync| D[(Primary Database)]
    D -.->|async replication| R[(Replica)]
    A -->|event| Q{{Message Queue}}
    Q --> W[Worker]
    W --> O[(Object Storage)]

    subgraph OBS[Observability]
      M[Metrics]
      L[Logs]
      T[Traces]
    end
    A -.-> OBS
```

## Component notation

| Shape | Meaning |
|---|---|
| Rectangle | Process or service |
| Cylinder | Durable storage |
| Hexagon or queue | Asynchronous channel |
| Cloud | External or managed service |
| Dashed box | Trust zone or region |
| Double border | Highly available or replicated component |

## Arrow convention

- Solid: request/response or synchronous dependency.
- Dashed: event, replication, or eventual propagation.
- Arrow head: primary initiating direction.
- Label protocol or operation.
- Add timeout and retry only when not obvious.

## Minimal diagram example

```mermaid
flowchart TB
    U[Mobile and Web] -->|HTTPS| EDGE[CDN and WAF]
    EDGE --> LB[Load Balancer]
    LB --> API[API Service]
    API -->|read/write| DB[(SQL Database)]
    API -->|cache| C[(Redis Cache)]
    API -->|job event| MQ{{Queue}}
    MQ --> W[Workers]
    W --> B[(Object Storage)]
    API -.-> OBS[Logs Metrics Traces]
```

## Diagram anti-patterns

- Every component is the same box color.
- Arrows without labels.
- Omitting the source of truth.
- Drawing no failure path.
- Hiding queues and workers.
- Treating a region as one component.
- Mixing logical and deployment views.
- Adding every product feature during the first draft.
