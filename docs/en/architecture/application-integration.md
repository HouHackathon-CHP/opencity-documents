<!-- SPDX-FileCopyrightText: 2026 HouHackathon-CHP
     SPDX-License-Identifier: Apache-2.0 -->
# Integrating applications with DX-OS

Core offers two API contracts, independent of any UI. The **[developer handbook](../developers/index.md)** documents files, every property and working examples.

| Requirement | Integration | Reference |
| --- | --- | --- |
| Forms, cases, roles and approvals | `dxos.bizapp.v1` executed by Core | [Tutorial](../developers/quickstart.md), [package reference](../developers/package-reference.md) |
| Branches, parallel work and timers | Declarative package with Flowable BPMN | [BPMN reference](../developers/bpmn-reference.md) |
| Maps, simulation, calculations, specialized persistence | Own backend registered with `dxos.connection.v1` | [Connection reference](../developers/connections.md) |
| Both | Connected backend with scoped access to package cases | [Runtime API](../developers/runtime-api.md) |

## Package lifecycle

1. Write `manifest.json`, `forms.json`, `workflows.json` and BPMN resources if needed.
2. The loader assembles a bundle with embedded XML; validate at `POST /api/apps/packages/validate`.
3. A tenant administrator installs at `POST /api/apps/packages`.
4. Clients retrieve forms, create cases and execute actions. Core checks schema, tenant and workflow policy.
5. Cases pin their revision. Disable blocks new cases while preserving existing records/history.

Headless Core does not require OpenCity's installer screen. A CLI, ProcureFlow's own UI or an administration client calls the same APIs. Installation does not generate a complete website or provision Keycloak users/roles. The [ProcureFlow walkthrough](../developers/procureflow.md) explains four declaration files and a separate UI.

## Connected backend lifecycle

Dynamic Registry **is implemented** in Core 1.4.0. Enable `CONNECTION_REGISTRY_ENABLED`, deploy a backend with DNS `{id}-backend`, register its manifest and issue scoped credentials. Gateway resolves `/api/{id}/...` for the tenant without adding business routes to Core source.

The backend authenticates inbound Gateway requests with its upstream secret and uses a separate credential for Data/Workflow/AI calls. `EXTRA_UPSTREAMS` remains a legacy option. Registration does not deploy containers, configure OIDC origins or implement domain logic.

See the [handbook](../developers/index.md) for grammar/API boundaries and [troubleshooting](../developers/troubleshooting.md) for failures.
