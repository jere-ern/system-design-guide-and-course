# Frontend design sample

This chapter illustrates a production-style frontend for a file-sharing and collaboration product. It emphasizes security, accessibility, responsiveness, and graceful failure.

## Example product

**Goal:** authenticated users create folders, upload files, share documents, and manage sharing permissions.

**Important requirements:**

- Keyboard and screen-reader operation.
- WCAG 2.2 AA-oriented contrast and interaction behavior.
- Responsive layouts from 320 px through widescreen.
- Secure uploads without exposing storage credentials.
- Fast initial content and predictable loading/error states.
- Offline resilience for recently viewed metadata.
- Respect for regional data and sharing rules.

## Frontend architecture

```mermaid
flowchart LR
    U[Browser] -->|HTTPS| EDGE[CDN and WAF]
    EDGE --> APP[Static Frontend]
    APP -->|API requests| GW[API Gateway]
    GW --> AUTH[Identity]
    GW --> API[Backend APIs]
    APP -->|prefetch| CACHE[(Browser Cache)]
    APP -->|signed URL| OBJ[(Object Storage)]
    API --> META[(Metadata Database)]
```

Serve static assets from a CDN and keep application state in the browser. A CDN improves delivery but does not enforce authorization.

## Component boundaries

| Component | Responsibility | Do not put here |
|---|---|---|
| App shell | Routing, global layout, session state | Domain business rules |
| Navigation | Keyboard navigation and active view | Authorization decisions |
| File list | Sorting, filtering, virtualization | Permanent ownership logic |
| Upload panel | Progress, validation, retry | Storage credentials |
| Sharing dialog | Recipient and permission selection | Server permission checks |
| Error boundary | Local recovery and reporting | Sensitive response details |
| Design system | Reusable accessible primitives | Page-specific behavior |

## State model

Separate server state, UI state, session state, and transient upload state.

```mermaid
stateDiagram-v2
    [*] --> Validating
    Validating --> Ready: Valid
    Validating --> Rejected: Invalid
    Ready --> RequestingUpload
    RequestingUpload --> Uploading
    Uploading --> Processing
    Processing --> Complete
    Uploading --> Paused
    Paused --> Uploading
    Uploading --> RetryableError
    RetryableError --> Uploading: Retry
    RetryableError --> Failed: Attempts exhausted
    Failed --> [*]
```

Generate stable chunk IDs so retries and resumable uploads remain idempotent.

## Secure upload flow

1. The frontend validates file type and size for fast feedback.
2. The backend authorizes the request and verifies limits.
3. The backend creates metadata and a short-lived signed upload URL.
4. The client uploads directly to object storage.
5. Storage events trigger malware scanning and processing.
6. The backend marks the file available only after required checks pass.
7. The client polls or receives an event for completion.

The frontend must never receive a long-lived cloud credential.

## Authorization and rendering

The frontend may hide unavailable actions for UX, but the backend remains authoritative:

- Hide Delete when the user lacks delete permission.
- Never place the real permission decision only in JavaScript.
- Re-fetch permissions after identity or workspace changes.
- Do not show private file names in public links or analytics.
- Clear sensitive state on logout and cross-tenant navigation.

## Accessibility requirements

| Area | Implementation |
|---|---|
| Semantics | Native buttons, links, labels, tables, and dialog elements |
| Keyboard | Visible focus, logical tab order, Escape dismissal, no trap |
| Screen readers | Accessible names, live status, correct headings |
| Motion | Respect `prefers-reduced-motion` |
| Text | Reflow at 200% zoom and 320 px viewport |
| Contrast | Test WCAG contrast, including disabled and focus states |
| Drag and drop | Provide file picker and keyboard equivalents |
| Upload feedback | Announce progress and final success/failure, not only with color |
| Images | Meaningful alt text or empty alt text for decorative images |

Example:

```html
<button type="button" aria-controls="file-picker">Choose files</button>
<input id="file-picker" type="file" multiple accept=".pdf,.png,.jpg,.jpeg,.docx">
<p id="upload-status" role="status" aria-live="polite"></p>
```

## Security controls

- Encode framework output rather than inserting raw HTML.
- Sanitize rich text with a maintained allowlist.
- Set CSP, frame restrictions, and safe cache headers.
- Use HttpOnly, Secure, and appropriately scoped session cookies.
- Protect mutating APIs against CSRF.
- Avoid secrets and sensitive data in URLs or analytics.
- Isolate and review third-party scripts.
- Use Subresource Integrity for pinned external assets.
- Use short-lived signed URLs and server-enforced MIME rules.
- Test path, script, and filename edge cases.

## Performance budget

| Signal | Starting target |
|---|---|
| LCP | Less than 2.5 seconds on a standard mobile network |
| INP | Less than 200 ms |
| CLS | Less than 0.1 |
| JavaScript | Route-level bundles and a measured initial limit |
| Images | Correct dimensions, modern formats, lazy load below the fold |
| Fonts | Preload critical files and use local/system fallbacks |
| API | Cache safe reads and cancel stale requests |

Measure real user data separately by region and device.

## Failure states

Every request needs:

- Loading state.
- Empty state.
- Stale or partial-data state.
- Retryable error.
- Permanent error.
- Offline or timeout state.
- Success confirmation.

Never replace the page with a blank screen. Preserve user input and offer a safe retry.

## Frontend checklist

- Can a keyboard user complete every core task?
- Does 200% zoom preserve access to controls?
- Are names and status announcements screen-reader friendly?
- Are permissions enforced by the backend?
- Are upload credentials short-lived and scoped?
- Are third-party scripts and CSP configured?
- Is stale or partial data clearly indicated?
- Do slow and failed API calls remain recoverable?
- Are p75/p95 performance targets measured in production?
