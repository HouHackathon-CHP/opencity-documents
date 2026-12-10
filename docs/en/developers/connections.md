<!-- SPDX-FileCopyrightText: 2026 HouHackathon-CHP
     SPDX-License-Identifier: Apache-2.0 -->
# dxos.connection.v1: independently deployed backends

Register a backend's routes, resource bindings and Core permissions. This is not a form/workflow package or a container deployment mechanism. Sources: [`data/app/connections.py`](https://github.com/HouHackathon-CHP/dxos-core/blob/6320b96c3c6173ce0817eaa5da9f717f51df894c/data/app/connections.py), [`gateway/app/main.py`](https://github.com/HouHackathon-CHP/dxos-core/blob/6320b96c3c6173ce0817eaa5da9f717f51df894c/gateway/app/main.py).

## Files and deployment prerequisites

The Registry input is **one JSON manifest**. Your repository still contains its own backend/frontend code, dependencies and deployment configuration. Enable dynamic resolution with `CONNECTION_REGISTRY_ENABLED=true`. The Gateway must reach the backend on DNS/service alias **`{id}-backend`**, for example `library-backend:8000`.

There is no arbitrary `backend_url`. Registry constructs `http://{id}-backend:{backend_port}`. `entrypoint` is frontend metadata, not the upstream target. Validation does not test backend connectivity.

## Every manifest property

| Property | Type / constraint | Required / default |
| --- | --- | --- |
| `format` | Exactly `dxos.connection.v1` | Required |
| `id` | `^[a-z][a-z0-9-]{0,47}$`, 1–48 characters | Required; no underscores |
| `name` | String, length 1–120 | Required |
| `version` | `major.minor.patch`; no leading zeroes except `0` | Required; no `v` or prerelease |
| `backend_port` | Integer 1–65535 | Optional; 8000 |
| `entrypoint` | `^/[A-Za-z0-9/_-]*$` | Optional; `/` |
| `scopes` | Unique array, at most 20 known scopes | Required; may be empty |
| `record_kinds` | Array of Resource, at most 50 | Optional; `[]` |
| `workflow_keys` | Array of Resource, at most 50 | Optional; `[]` |
| `package_ids` | Array of Resource, at most 50 | Optional; `[]` |
| `delegation_roles` | Array of Resource, at most 20 | Optional; `[]` |
| `public_get` | Array of relative paths, at most 100 | Optional; `[]` |

Resource pattern: `^[A-Za-z0-9_-]{1,128}$`; each resource list must be unique. Reserved application IDs: `data`, `workflow`, `apps`, `connections`, `connector`, `identity`, `gateway`, `audit`, `analytics`, `intelligence`.

### Cross-field rules

- Any `records.*`/`objects.*` scope requires nonempty `record_kinds`.
- Any `workflow.*` scope requires nonempty `workflow_keys`.
- Any `packages.*`/`cases.*` scope requires nonempty `package_ids`.
- Nonempty `delegation_roles` requires `identity.delegate`. Delegating `admin` or `public` is forbidden.
- Record/workflow/package bindings are exclusive to one connection per tenant; a conflict returns 409.

## Complete manifest example

```json
--8<-- "examples/connection/manifest.json"
```

Download [manifest](../../examples/connection/manifest.json) and [schema](../../schemas/connection.schema.json). This is a contract for a library backend you must implement, not a ready-made library service in the documentation repository.

### public_get

`catalog` and `catalog/{id}` permit anonymous GETs to `/api/library/catalog` and `/api/library/catalog/book-1`. No leading slash. Pattern: `[a-z0-9.-]+(?:/(?:[a-z0-9.-]+|\{id\}))*`, with no `.`/`..` segments. `{id}` matches one Gateway-approved segment, not arbitrary depth.

Anonymous requests use `PUBLIC_TENANT` (default `demo`), since no login identifies a tenant. This does not expose POST/PATCH. An invalid supplied token still fails authentication rather than falling back to anonymous. The backend must implement public-role access for these endpoints.

## Thirteen scopes and actual routes

These routes use application credentials `dxapp.*`. Only the listed methods/paths are allowed; scopes are not unrestricted wildcards.

| Scope | Gateway method / route |
| --- | --- |
| `records.read` | GET `/api/data/records`, `/records/{id}`, `/records/{id}/history` |
| `records.write` | POST `/api/data/records`; PATCH `/api/data/records/{id}` |
| `objects.read` | GET `/api/data/objects/{id}` |
| `objects.write` | POST `/api/data/objects` |
| `objects.scan` | POST `/api/data/objects/scan` |
| `workflow.read` | GET `/api/workflow/definitions`, `/instances`, `/instances/{id}` |
| `workflow.start` | POST `/api/workflow/instances` |
| `workflow.act` | POST `/api/workflow/instances/{id}/actions/{action}` |
| `packages.read` | GET `/api/workflow/apps/packages`, `/api/workflow/apps/packages/{id}/models/{model}/form` |
| `cases.read` | GET `/api/workflow/apps/cases`, `/api/workflow/apps/cases/{id}` |
| `cases.create` | POST `/api/workflow/apps/packages/{id}/models/{model}/cases` |
| `intelligence.classify` | POST `/api/intelligence/classify` |
| `identity.delegate` | Supports identity forwarding on already granted routes, not user administration |

Abbreviated paths in a row retain its `/api/data` or `/api/workflow` prefix. V1 `dxapp.*` cannot access `/api/apps`, `/api/identity` or `/api/connections`; it cannot install packages, PATCH cases or complete BPMN case tasks. `workflow.act` is the instance API scope, not permission for every package action. Service-level resource, role and ownership checks remain active.

## Register and issue a credential

From the docs repository, with an administrator's JWT in the correct tenant and realm role `admin`:

```powershell
$Gateway = 'http://localhost:8000'
$Headers = @{ Authorization = "Bearer $env:DXOS_TOKEN" }
$Manifest = Get-Content docs/examples/connection/manifest.json -Raw
Invoke-RestMethod -Method Post -Uri "$Gateway/api/connections/applications/validate" -Headers $Headers -ContentType 'application/json' -Body $Manifest
$Install = Invoke-RestMethod -Method Post -Uri "$Gateway/api/connections/applications" -Headers $Headers -ContentType 'application/json' -Body $Manifest
$Credential = Invoke-RestMethod -Method Post -Uri "$Gateway/api/connections/applications/library/credentials" -Headers $Headers -ContentType 'application/json' -Body '{"scopes":["records.read","records.write"]}'
$AppHeaders = @{ Authorization = "Bearer $($Credential.token)" }
Invoke-RestMethod -Method Post -Uri "$Gateway/api/data/records" -Headers $AppHeaders -ContentType 'application/json' -Body '{"kind":"library-book","payload":{"title":"Example book"}}'
```

First installation returns `upstream_secret`, which your backend uses to authenticate Gateway requests. Later reads/reinstallations do not return it. A separate credential, `dxapp.<id>.<random>`, authorizes backend → Core calls. Its token is returned only at issuance; the database stores a digest. Keep both secrets out of frontends and Git. Do not print `$Credential` in shared terminals.

| Endpoint under `/api/connections/applications` | Purpose |
| --- | --- |
| GET | List tenant connections |
| POST `/validate` | Validate; no deployment |
| POST | Install (201) or upgrade manifest |
| POST `/{id}/disable`, `/{id}/enable` | Disable/enable routing and credential use |
| GET `/{id}/history` | Lifecycle and credential history |
| POST `/{id}/credentials` | Body `scopes`: 1–20 scopes, subset of the enabled installation |
| GET `/{id}/credentials` | Metadata without token values |
| POST `/{id}/credentials/{credential_id}/revoke` | Revoke credential |

A changed manifest requires a strictly higher numeric version tuple. Identical content is idempotent. Upgrade does not automatically re-enable a disabled connection. Removing a resource from a manifest does not release its existing binding; v1 has no uninstall/release endpoint. Revoked credentials cannot be reused.

## User identity versus application identity

Inbound: client JWT → Gateway resolves the tenant's connection → backend receives verified context and upstream secret. The backend must validate that secret and reject forged direct context headers.

Outbound: application credential → Core applies scope/resource restrictions. Without delegation the actor is `application:library` with role `citizen`. If the backend must act for an authenticated person, explicitly grant `identity.delegate` and allowed business roles. The trusted backend may send `X-DXOS-User` and `X-DXOS-Roles`; Gateway derives tenant from the credential and intersects the role allowlist. This trusts the authorized backend; it does not independently verify a second user's JWT.

`EXTRA_UPSTREAMS` remains a legacy compatibility path. Dynamic Registry is already implemented. Correctly registered applications do not require a new hard-coded Gateway route, while backend deployment, OAuth configuration and permissions remain necessary.
