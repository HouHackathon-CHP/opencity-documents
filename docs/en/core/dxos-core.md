<!-- SPDX-FileCopyrightText: 2026 HouHackathon-CHP
SPDX-License-Identifier: Apache-2.0 -->

# DX-OS Core

The core is headless; `/apps` UI lives in the frontend repository. See [Architecture](../architecture/overview.md) and [Application integration](../architecture/application-integration.md).

| Component | Implementation | Responsibility |
| --- | --- | --- |
| Identity | Keycloak 26.4.0 | OIDC/PKCE, accounts, tenant and roles |
| Gateway | FastAPI + PyJWT | JWT, CORS, routing, trusted headers; not APISIX |
| Data | FastAPI + PostgreSQL | Tenant-scoped JSON records and history |
| Object store | SeaweedFS 4.48 | Internal S3 attachment storage |
| Scanner | ClamAV 1.4.7 | INSTREAM scan before storage; 422 for malware, 503 for scanner failure |
| Workflow API/package runtime | FastAPI + PostgreSQL | Compatibility API, package revisions, cases, permissions, history |
| BPMN engine | Flowable 7.2.0 | Process/task execution, parallel/decision gateways, delegation and timers |

## API boundaries

Authenticated browser clients use `/api/apps` for packages/cases and `/api/opencity` for civic operations. Generic `/api/data` and `/api/workflow` require `dxos-cli` at the Gateway. Internal backends use the internal secret and forwarded identity, with their own domain checks. Package validation, installation and disabling require a tenant administrator. Model visibility, case access and task execution have separate permission checks.

## Report compatibility

New reports use Flowable when `WORKFLOW_REPORT_ENGINE=flowable`, as configured in Compose; legacy JSON instances remain supported. Core states are `submitted → triaged → assigned → resolved`. OpenCity acceptance/transfer statuses live in backend routing metadata. Assignment passes `due_at`; reassignment reschedules the timer. Escalation preserves `assigned` and exposes `sla_escalated`; responses include `workflow_engine`.

Core metadata and Flowable commit separately. Business keys, creation idempotency and reconciliation support recovery; they do not provide a distributed transaction.

## Uploads and operations

The backend validates photos and calls `/objects/scan` before creating a report with a photo. Data scans again before writing to SeaweedFS. Later storage/workflow failures may still retain a record with warnings; preflight does not make the entire operation atomic. Scanning is signature-based and cannot detect all malware.

Database history is not a hash-chain ledger. Core scripts cover backup/restore drills, outage smoke tests and source packaging. See [Operations](../operations/testing-cicd.md) and the [source README](https://github.com/HouHackathon-CHP/dxos-core#readme) for commands and SBOM scope.

## Build an integration

Use the [developer handbook](../developers/index.md) for tutorials, package/connection field references, BPMN, runtime APIs and downloadable examples.
