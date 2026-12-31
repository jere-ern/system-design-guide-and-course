# Security and operations

## Threat model

For each component, document:

- Assets.
- Actors.
- Trust boundaries.
- Entry points.
- Authentication.
- Authorization.
- Abuse cases.
- Data classifications.
- Logging and audit.
- Secrets.
- Deletion and retention.

Security is especially weak when architecture diagrams omit who can call which component and where identity changes.

## Identity and access

Use standard protocols and tested libraries:

- OAuth 2.0 for delegated authorization.
- OpenID Connect for identity.
- mTLS for service-to-service identity when suitable.
- Short-lived credentials for workloads.
- Central secret management.

Never put a long-lived shared API key in a client.

Separate:

- Human identity.
- Service identity.
- Tenant identity.
- Administrative identity.

Apply least privilege. Make authorization decisions close to the protected resource and audit denied and privileged actions.

## Transport and data protection

- HTTPS/TLS for external traffic.
- mTLS or encrypted private networks for sensitive service traffic.
- Encryption at rest for databases and object storage.
- Key rotation and recovery.
- Secure secret injection.
- Signed object URLs with short lifetimes.
- Hashing and password-specific KDFs for passwords.

Do not log secrets, tokens, cookies, personal data, or raw request bodies unnecessarily.

## Defense in depth

```mermaid
flowchart LR
    I[Internet] --> WAF
    WAF --> LB[Load balancer]
    LB --> G[API gateway]
    G -->|authn + authz| S[Service]
    S -->|service identity| D[(Data)]
    S --> LOG[Audit and telemetry]
```

Security controls should cover:

- TLS and network boundaries.
- Input validation.
- Output encoding.
- Authorization.
- Rate and abuse limits.
- Dependency and supply-chain checks.
- Secrets and key management.
- Audit and incident response.

## Multi-tenancy

Document how tenants are isolated:

- Tenant ID and mandatory authorization scope.
- Database row, schema, or cluster isolation.
- Cache and queue key isolation.
- Rate limits and quotas.
- Blob and search index isolation.
- Audit and support access.

Test cross-tenant access as a denial case.

## Availability and recovery

Define:

- SLI: measurable signal, such as successful requests or fresh events.
- SLO: target, such as 99.9% successful reads.
- SLA: externally committed consequence.
- RTO: target time to restore service.
- RPO: maximum acceptable data loss.

Use error budgets to constrain change and incident risk. A 99.9% SLO for each dependency does not necessarily produce the same end-to-end result.

## Disaster recovery

Choose and test:

- Backup frequency.
- Backup encryption.
- Cross-region copies.
- Restore procedure.
- DNS and traffic failover.
- Data conflict resolution.
- RTO and RPO tests.
- Operational runbooks.

A backup that has never been restored is not a recovery plan.

## Observability

Use the three linked pillars:

| Pillar | Question |
|---|---|
| Metrics | Is the system healthy at this moment and over time? |
| Logs | What happened to this request or event? |
| Traces | Which components participated and how long did they take? |

Every request or job should propagate a correlation ID. Redact or omit sensitive fields at collection time.

## Useful alerts

Alert on symptoms and SLO burn:

- High latency tail.
- Elevated request error rate.
- Queue growth or oldest message age.
- Replication lag.
- Disk and memory pressure.
- Worker restarts.
- Certificate expiry.
- Failed backup or restore test.
- Unusual authorization failures.

Avoid alert storms. One incident alert should link to a runbook and ownership.

## Deployment and operations

- Immutable or reproducible builds.
- Small, reviewed deployments.
- Resource requests and limits.
- Rolling, blue-green, or canary release.
- Feature flags for risky behavior.
- Automatic rollback thresholds.
- Schema compatibility before application deployment.
- Chaos and failure testing for critical dependencies.

Deploy database changes in backward-compatible phases:

1. Add a new optional field or table.
2. Dual-read or dual-write only if required.
3. Backfill and verify.
4. Deploy readers/writers.
5. Remove old compatibility.
