<!-- SPDX-FileCopyrightText: 2026 HouHackathon-CHP
     SPDX-License-Identifier: Apache-2.0 -->
# DX-OS Core developer handbook

Build a business application on Core: choose an integration, write declarations, validate them, install and call the runtime. This reference describes **Core 1.4.0**, pinned to commit [`6320b96`](https://github.com/HouHackathon-CHP/dxos-core/tree/6320b96c3c6173ce0817eaa5da9f717f51df894c). Unsupported properties are not implicit future features.

## Choose an integration

| | Declarative package: `dxos.bizapp.v1` | Connected application: `dxos.connection.v1` |
| --- | --- | --- |
| Suitable for | Forms, cases, state transitions and approvals | Domain logic, maps, external data and custom APIs |
| Business backend | Core's existing runtime | Your own deployed backend |
| Files | Three JSON files; BPMN resources for Flowable | One connection manifest, plus application code and deployment configuration |
| Data validation | Core validates case payloads against forms | Your backend validates domain data before calling Core |
| Interface | Build a client or use a compatible generic form client | Build web/mobile clients |
| Registration | `POST /api/apps/packages` | `POST /api/connections/applications` |
| Real example | ProcureFlow | OpenCity |

**Core is headless.** Installing a manifest does not generate a complete website, deploy a connected application's container or provision Keycloak users/roles. The integrations can be combined: a connected backend may receive scopes to create/read cases in an installed package.

## Learning path

1. [First package: leave approval](quickstart.md) — files to a completed case.
2. [Manifest, forms and JSON workflow reference](package-reference.md) — every property and cross-reference rule.
3. [BPMN reference](bpmn-reference.md) — branching, parallel work, timers and task policies.
4. [Runtime API and lifecycle](runtime-api.md) — authentication, permissions, versions, retries and delegation.
5. [Connected backends](connections.md) — Registry, scopes, credentials and routing.
6. [ProcureFlow walkthrough](procureflow.md) — a multi-step example with its own interface.
7. [Errors and limitations](troubleshooting.md) — syntax, semantics, access and engine failures.

## Vocabulary

| Term | Meaning |
| --- | --- |
| Tenant | Organization boundary derived from verified identity, not an arbitrary payload property |
| Package | Declaration containing an ID, version, models, forms and workflows |
| Model | A type of case, such as `request`; not a SQL table declaration |
| Form | Schema of a model's payload fields |
| Workflow | JSON state machine or a restricted BPMN specification executed through Flowable |
| Case | Business record pinned to the package revision used at creation |
| Task | Active BPMN work item; runtime `task_id` differs from its XML definition key |
| Action / outcome | Operation name submitted to the API / its resulting state |
| Bundle | API JSON containing `manifest`, `forms`, `workflows`, with XML embedded |
| Connection | Registration of an independently deployed backend |

## Syntax conventions

- Standard UTF-8 JSON: quoted property names, no comments or trailing commas.
- Strict types: `2` differs from `"2"`, and `true` differs from `1`.
- Strict declaration models reject unknown properties. Do not add `$schema`, `tenant_id` or `backend_url` to submitted manifests.
- Required means the key must exist. A default applies when omitted; it does not automatically permit `null`.
- IDs are case-sensitive. Package and connection ID patterns differ; use the relevant reference.
- Downloadable examples are Apache-2.0 code that you can adapt.

## Machine-readable schemas and verification

Download schemas generated from the pinned Core models: [Bundle](../../schemas/bizapp.schema.json), [Connection](../../schemas/connection.schema.json), [BPMN spec](../../schemas/bpmn.schema.json), [JSON workflow](../../schemas/json-workflow.schema.json).

Schemas check structure. Cross-references, roles, graph rules, the XML allowlist and runtime authorization also require Core code. Bundle's dynamic `workflows` map does not automatically apply the separate workflow schemas to its values; use the matching reference and validation API.

CI runs [`scripts/check_examples.py`](https://github.com/HouHackathon-CHP/opencity-documents/blob/dev/scripts/check_examples.py) against the pinned Core source. It checks valid/invalid inputs, schema drift and a JSON create–approve–tenant-isolation flow using a temporary database. It does not replace full-stack Keycloak/Gateway/Flowable testing.
