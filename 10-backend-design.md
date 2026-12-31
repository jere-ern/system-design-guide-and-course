# Backend design sample

This chapter illustrates a secure backend for the file-sharing example. It combines a modular API, object storage, metadata storage, asynchronous processing, and operational controls.

## Logical architecture

```mermaid
flowchart LR
    C[Client] -->|HTTPS| WAF[WAF and CDN]
    WAF --> LB[Load Balancer]
    LB --> GW[API Gateway]
    GW --> API[Application API]
    API --> AUTH[Identity]
    API --> DB[(PostgreSQL)]
    API --> CACHE[(Redis Cache)]
    API --> OBJ[(Object Storage)]
    API --> QUEUE{{Work Queue}}
    QUEUE --> SCAN[Malware Scanner]
    QUEUE --> PROCESS[Metadata Worker]
    SCAN --> DB
    PROCESS --> DB
    API -.-> OBS[Logs Metrics Traces]
```

Start as a modular monolith unless independent deployment or scaling clearly justifies splitting components.

## Service boundaries

| Module | Owns |
|---|---|
| Identity | Login, token validation, identity mapping |
| Workspace | Tenant, membership, role |
| Files | Metadata, lifecycle, sharing |
| Upload | Storage preparation and upload state |
| Scan | Malware and content verification |
| Search | Search documents and permissions |
| Audit | Security-relevant event history |

Do not expose internal database rows directly in public APIs.

## Core data model

```text
Tenant
  id, status, region, storage_quota

User
  id, tenant_id, identity_subject, status

Membership
  tenant_id, user_id, role

File
  id, tenant_id, owner_id, object_key, name
  size, content_type, checksum, state, retention_until

Permission
  tenant_id, file_id, principal_type
  principal_id, role, expires_at

AuditEvent
  tenant_id, actor_id, action, resource_type
  resource_id, outcome, occurred_at
```

Use database-enforced tenant foreign keys and row-level authorization where supported. Store object keys with a tenant-scoped random identifier, never a raw user filename.

## API contract

```text
POST   /v1/files/uploads
GET    /v1/files/{fileId}
PATCH  /v1/files/{fileId}
DELETE /v1/files/{fileId}
POST   /v1/files/{fileId}/permissions
DELETE /v1/files/{fileId}/permissions/{permissionId}
GET    /v1/files/{fileId}/download
GET    /v1/files/{fileId}/events
```

Document a stable error shape:

```json
{
  "error": {
    "code": "PERMISSION_DENIED",
    "message": "The requested action is not allowed.",
    "request_id": "req_01..."
  }
}
```

Never return SQL errors or stack traces. Use machine-readable codes and optional trace IDs.

## Secure upload API

Request:

```json
{
  "name": "quarterly-plan.pdf",
  "size": 184320,
  "content_type": "application/pdf",
  "checksum": "sha256..."
}
```

Response:

```json
{
  "file_id": "file_01...",
  "upload": {
    "url": "https://storage.example/upload/...",
    "method": "PUT",
    "expires_at": "2026-12-31T17:30:00Z",
    "required_headers": {
      "Content-Type": "application/pdf",
      "If-None-Match": "*"
    }
  }
}
```

Authorize and validate before creating the signed URL. Bind it to tenant, file ID, content type, size, and expiry. Reject mismatched metadata after upload and quarantine files until scanning completes.

## Download authorization

```mermaid
sequenceDiagram
    participant Client
    participant API
    participant Policy
    participant Storage

    Client->>API: GET download
    API->>Policy: Authenticate and authorize
    Policy-->>API: Allowed
    API->>Storage: Create signed URL
    Storage-->>API: Short-lived URL
    API-->>Client: Signed URL
    Client->>Storage: Download
```

The signed URL should be short-lived and tied to object state and tenant scope. Public links require expiry, rate limits, and revocation.

## Idempotency

Accept `Idempotency-Key` for mutating requests:

```text
POST /v1/files/uploads
Idempotency-Key: 9b7e...
```

Persist tenant, actor, endpoint, key, request hash, response status/body, and expiry. Reject if the key maps to a different request. Use database uniqueness and transactions to prevent duplicate creation.

## Async processing

After object upload:

1. Emit `File.Uploaded` once.
2. Set `state = scanning`.
3. Run malware and format validation.
4. Recalculate or verify the checksum.
5. On success, emit `File.Available`.
6. On failure, emit `File.Rejected` and quarantine or delete the object.

Workers must be idempotent. A retry after a crash must not publish the availability event twice or grant access incorrectly.

Use at-least-once queue delivery, a database outbox/inbox, poison-message limits, dead-letter review, and tenant/correlation IDs in every event.

## Consistency model

| Operation | Requirement |
|---|---|
| Create file | Metadata transaction is authoritative |
| Upload object | Eventually linked to metadata |
| Scan result | Availability is the only safe state transition |
| Sharing update | Permission reads must reflect authorization consistently |
| Delete | Revoke access immediately; cleanup may be asynchronous |
| Audit | Security event is durable near the action |

Use strong consistency for authorization and state transitions. Cache only derived or tolerably stale permissions.

## Scaling design

Start with one application instance and PostgreSQL. Scale after evidence:

- Add read replicas only after proving replica lag is acceptable.
- Use Redis for bounded caches and distributed locking.
- Partition object storage by tenant and random file ID.
- Shard only if database capacity or tenant isolation justifies it.
- Autoscale by CPU, latency, queue depth, and concurrency.
- Rate-limit by tenant, user, IP, endpoint, and operation.
- Bulkhead large uploads and support tools.

## Resilience

Apply connection/response deadlines, retryable status classification, exponential backoff with jitter, circuit breakers, queue back pressure, worker concurrency limits, graceful shutdown, and backward-compatible deployments.

## Security

### Authentication

- Verify issuer, audience, expiry, and signature.
- Use short-lived access tokens.
- Rotate signing keys with overlap.
- Revoke sessions and sensitive shares promptly.

### Authorization

For each protected operation:

```text
tenant exists
actor is authenticated
actor is in tenant
membership is active
required role or permission exists
resource belongs to tenant
resource state permits action
rate and quota limits pass
```

Apply authorization at API and data boundaries.

### Secrets

Use a secret manager. Keep secrets out of source, logs, environment dumps, and images. Rotate credentials and separate human, CI, and runtime identities.

### Input and output

- Limit JSON and multipart sizes.
- Validate filename, MIME, size, encoding, and extension.
- Remove control characters and prevent path traversal.
- Redirect or encode untrusted values.
- Strip sensitive fields from logs and traces.

### Audit

Record actor, tenant, action, outcome, resource ID, source trust boundary, correlation ID, timestamp, and privileged or denied status. Never include file contents or secrets.

## Observability

Dashboard for request rate, p50/p95/p99 latency, 4xx/5xx errors, authorization denials, upload and scan success, queue age, worker retries, database locks, storage quota, and backup status.

Alerts should describe the user or service symptom and include a runbook.

## Operations and recovery

Define RTO/RPO, database backup and restore, object replication, key recovery, region failover, worker replay, queue drain, metadata repair, revocation propagation, and deletion.

A backup that has never been restored is not a recovery plan.

## Deployment sequence

1. Deploy optional database fields.
2. Deploy workers that understand both formats.
3. Deploy API fallback or dual-read behavior.
4. Backfill or verify data.
5. Enable the feature.
6. Monitor authorization, latency, and failures.
7. Remove obsolete compatibility paths.

## Backend checklist

- Is every public action authorized by tenant and resource?
- Are mutating writes idempotent?
- Are upload credentials short-lived and scoped?
- Are object and metadata transitions safe under retry?
- Are secrets and personal data excluded from logs?
- Do queues and workers enforce back pressure?
- Can the system recover without losing authorization state?
- Can a backup be restored within RTO?
- Is there a test for cross-tenant access?
