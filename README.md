# System Design Repository Guide

This guide combines established, human-curated open-source system-design resources into a practical engineering handbook. It is about **building and reasoning about systems**, not about replacing architecture judgment with a fixed recipe.

The research scope is **10 long-lived or well-maintained GitHub repositories** found through repository searches. It excludes repositories whose main purpose is AI-generated study material and repositories that only scraped or restated other material without useful provenance. Every technical claim here is synthesized into original wording and linked to one or more source repositories.

## Read this first

### Interactive course

Open [`index.html`](index.html) directly, or serve the folder locally:

```bash
cd system-design-guide-and-course
python3 -m http.server 4173
```

Then visit `http://127.0.0.1:4173`.

The interactive course includes chapter navigation, full-text search, reading progress, previous/next controls, dark mode, diagram source panels, and shareable chapter links.

1. [Repository catalog](01-repository-catalog.md) - what to read and why.
2. [Foundations](02-foundations.md) - requirements, estimation, trade-offs, networking, and APIs.
3. [Architecture](03-architecture.md) - monoliths, services, events, and deployment boundaries.
4. [Databases and data](04-databases-and-data.md) - SQL, NoSQL, indexing, replication, sharding, and data modeling.
5. [Scale and large-data handling](05-scale-and-large-data.md) - caching, queues, streams, partitioning, and back pressure.
6. [Security and operations](06-security-and-operations.md) - identity, transport, secrets, resilience, observability, and recovery.
7. [Diagrams and visual colors](07-diagrams-and-colors.md) - architecture notation and an accessible visual palette.
8. [Interview and learning path](08-learning-path.md) - a repeatable design method and 12-week progression.
9. [Frontend design sample](09-frontend-design.md) - an accessible, resilient client architecture.
10. [Backend design sample](10-backend-design.md) - a secure, scalable service and data architecture.

## One-sentence design rule

Start with requirements and constraints, choose the fewest components that meet them, make data and failure behavior explicit, and add complexity only where measurements or a concrete risk justify it.

## Core workflow

```mermaid
flowchart LR
    A[Clarify functional requirements] --> B[Estimate scale and traffic]
    B --> C[Define SLOs and failure modes]
    C --> D[Draw data and request flows]
    D --> E[Choose storage and consistency]
    E --> F[Add resilience and scale]
    F --> G[Security and cost review]
    G --> H[Identify bottlenecks and test assumptions]
```

## Source policy

- Primary sources are the README and files in each linked repository.
- Curated lists point to engineering blogs and primary standards when available.
- Product claims and exact implementation details should be checked against the linked current documentation.
- Links can become stale; repository names and concepts remain useful starting points.
- No repository listed here was included merely because it was mass-produced or AI-generated.
