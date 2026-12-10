<!-- SPDX-FileCopyrightText: 2026 HouHackathon-CHP
     SPDX-License-Identifier: Apache-2.0 -->
# Package runtime API and lifecycle

Paths are relative to Gateway, for example `http://localhost:8000`. Send `Authorization: Bearer <access_token>` and `Content-Type: application/json` for JSON requests. Tenant is derived from verified identity. Frontends must not call container ports directly or send the internal gateway secret.

## Accounts and permissions

Package administration currently requires realm role **`admin`** within the tenant. The identity facade's `tenant_admin` role is not an automatic substitute. Business users need the model and workflow roles; a manifest does not provision them. `admin` does not bypass task role checks or the no-self-approval policy when performing actions.

Web/mobile JWTs use `/api/apps/...`. Raw `/api/data` and `/api/workflow` routes accept human JWTs only for client `dxos-cli`; do not move browser calls to `/api/workflow/apps` to bypass access checks. Application credentials have the separately documented [connection routes](connections.md).

## Installation endpoints

| Method and path | Body / query | Success | Permission |
| --- | --- | --- | --- |
| `POST /api/apps/packages/validate` | Bundle | 200: `valid`, `id`, `version` | `admin` |
| `POST /api/apps/packages` | Bundle | 201: `id`, `version`, `enabled` | `admin` |
| `GET /api/apps/packages` | None | 200: array of visible packages/models | Model role or admin, within tenant |
| `POST /api/apps/packages/{package}/disable` | None | 200: `id`, `enabled:false` | `admin` |
| `GET /api/apps/packages/{package}/models/{model}/form` | None | 200: `package`, `version`, `model`, `fields` | Any create/read/edit model role, or admin |
| `POST /api/apps/reconcile` | None | 200: per-case BPMN results | `admin` |

V1 has no destructive uninstall/delete package API. Disabling prevents new cases; it does not erase data or stop all active processes.

## Case endpoints

| Method and path | Body / query | Success |
| --- | --- | --- |
| `POST /api/apps/packages/{package}/models/{model}/cases` | `{"payload":{...}}`; optional `Idempotency-Key` header | 201: case |
| `GET /api/apps/cases` | Optional `package`; `offset` ≥0 default 0; `limit` 1–200 default 50 | 200: visible cases, newest first |
| `GET /api/apps/cases/{id}` | None | 200: detail, pinned form, permissions, history, workflow/BPMN |
| `PATCH /api/apps/cases/{id}` | `{"payload":{...}}` | 200: updated case |
| `POST /api/apps/cases/{id}/actions/{action}` | No body required; optional BPMN `task_id` | 200: case, plus snapshot for BPMN |
| `POST /api/apps/cases/{id}/tasks/{task_id}/delegate` | `{"user":"<Keycloak-sub>"}` | 200: BPMN snapshot |
| `POST /api/apps/cases/{id}/tasks/{task_id}/resolve` | None | 200: BPMN snapshot |

**PATCH replaces the entire payload**, rather than merging keys. Include all required fields from the case's pinned form, not the latest package version. Delegation and resolution require BPMN.

### Basic response

```json
{
  "id":"<case-uuid>", "package":"leave-request", "version":"1.0.0",
  "model":"request", "owner":"<keycloak-sub>",
  "payload":{"reason":"Family leave","days":2},
  "state":"submitted", "created_at":"<ISO-8601 timestamp>"
}
```

Detail adds `form`, `permissions.edit` and `history` entries with actor/action/details/created_at. JSON workflows expose `workflow.engine="json"`, `workflow.completed`, `workflow.tasks[*].allowed_actions`. Flowable exposes `bpmn` with process_id/state/completed/tasks and `engine_history`.

Use `allowed_actions` and `can_resolve_delegation` for buttons. Authorization is rechecked by the API; visible buttons are not an access-control boundary.

## Lifecycle and revisions

```mermaid
flowchart LR
    A[Write files] --> B[Validate]
    B --> C[Install revision]
    C --> D[Create pinned case]
    D --> E[Process and audit]
    C --> F[Disable]
    F --> G[Block new cases]
    F --> E
```

- Revision key: `(tenant, package.id, version)`. Different normalized content under the same key returns **409**.
- Reinstalling identical content/version enables the package. Reinstalling an older stored revision can select it again; packages do **not** enforce increasing version numbers as the connection Registry does. Increment versions for releases and perform rollbacks deliberately.
- Cases keep their original form, access policies and workflow. Installing v2 does not migrate v1 cases.
- Disable blocks active form retrieval and new cases with **409**. Existing case reads, edits and actions still use pinned policies.
- BPMN installation deploys to Flowable. Installing a supported package does not require restarting Core. OAuth origins and infrastructure changes remain deployment concerns.

## Idempotency and engine recovery

`Idempotency-Key` is at most 128 characters, scoped to tenant + user + package + model + key. Generate one UUID per new business request and keep it across retries. Same key/payload returns the existing case; different payload returns 409. The package must still be enabled and the submitted payload valid. If a case's payload has subsequently changed, retrying its original body can return 409.

An engine failure after persisting a case may return 503 with `detail.case_id`. Keep the case ID/key; do not blindly start a new request with a new key. Once Flowable recovers, inspect the case and let an admin call `/api/apps/reconcile`. Runtime searches by business key before starting a missing process to reduce duplication. A 200 reconcile response can contain individual `ok:false` results.

Case listing may include `engine_status:"unavailable"` after an engine 503; detail/actions may fail. Distinguish engine unavailability from a missing record.

## Task delegation

1. Recipient must be in the same tenant, have the task role and model read access, and have authenticated through the package API so Core remembers the principal.
2. Sender must be authorized for the task. Self-delegation and delegation to the starter when forbidden are rejected.
3. Send the recipient's `sub`, not username/email.
4. A pending delegate resolves the task instead of completing an action.
5. The original owner completes it after resolution. Refresh the snapshot between steps.

## Error codes

401: authentication; 403: policy/access; 404: absent or hidden resource; 409: version/state/idempotency/disable conflict; 422: declaration/payload validation; 503: engine configuration or availability. See [troubleshooting](troubleshooting.md).
