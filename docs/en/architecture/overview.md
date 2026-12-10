<!-- SPDX-FileCopyrightText: 2026 HouHackathon-CHP
SPDX-License-Identifier: Apache-2.0 -->

# DX-OS architecture and application extension

DX-OS provides headless shared services. Domain applications retain their own logic and UI. Declarative packages are an optional path for form, case and approval applications, not a requirement to rewrite OpenCity as manifests.

| Layer | Responsibility | Current mapping |
| --- | --- | --- |
| 1 — Core services | Identity, gateway, records/files, workflow and package runtime; API only | `dxos-core`: Keycloak, FastAPI, PostgreSQL, SeaweedFS, ClamAV and Flowable |
| 2 — H-P-D-I capabilities | Reusable user experiences and human/process/data/AI capabilities | `/apps` supplies a shared case/task UI; AI currently mainly serves OpenCity |
| 3 — Domain applications | Specialized rules and experiences | OpenCity backend and civic Web/Android screens |

Layers describe responsibilities, not frontend/backend/database placement. A frontend repository may contain both shared Layer 2 UI and specialized Layer 3 screens. The implementation does not cover the entire reference H-P-D-I framework.

## Request paths

```mermaid
flowchart LR
    UI[Web /apps] -->|JWT /api/apps| GW[FastAPI Gateway]
    CITY[OpenCity Web and Android] -->|JWT /api/opencity| GW
    GW --> KC[Keycloak]
    GW --> APP[Package runtime]
    GW --> BE[Domain backend]
    BE --> DATA[Data API]
    BE --> WF[Workflow API]
    APP --> FLOW[Flowable]
    WF --> FLOW
    APP --> PG[(PostgreSQL)]
    FLOW --> PG
    DATA --> PG
    DATA --> AV[ClamAV scan before storage]
    AV --> S3[SeaweedFS]
```

Declarative applications install models, forms, roles and BPMN per tenant, without rebuilding the core. Coded applications have their own backend/UI and integrate through core APIs. Register a `dxos.connection.v1` manifest in the dynamic Registry for tenant-scoped routing; `EXTRA_UPSTREAMS` remains a legacy configuration path. It does not provision roles, UI or business integration.

Gateway validates JWT and constructs trusted identity headers. Browser clients may use authenticated `/api/apps`; human JWTs on raw `/api/data` and `/api/workflow` routes require `dxos-cli`. Connected backends use scoped application credentials through Gateway and enforce domain permissions.

New report instances use Flowable behind the existing API; legacy JSON instances remain supported. Uploads fail closed if ClamAV is unavailable. Signature scanning cannot guarantee detection of all malware. Core maintains hash-chained audit with Ed25519 checkpoints and supports Parquet export/DuckDB analysis. Externally retained checkpoints improve detection of full-chain rewrites; this is not absolute immutability against a database administrator.

See [Application integration](application-integration.md) for examples and current limitations. Dynamic Registry is implemented; an SDK and arbitrary BPMN service connectors remain unimplemented. See the [developer handbook](../developers/index.md) for field-level contracts and tested examples.
