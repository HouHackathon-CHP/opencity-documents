<!-- SPDX-FileCopyrightText: 2026 HouHackathon-CHP
     SPDX-License-Identifier: Apache-2.0 -->
# ProcureFlow package walkthrough

The independent procurement example is in [`dxos-core/examples/procureflow`](https://github.com/HouHackathon-CHP/dxos-core/tree/6320b96c3c6173ce0817eaa5da9f717f51df894c/examples/procureflow). It does not require OpenCity's backend. `package/` declares the business model; `web/` provides its own Core API client; `scripts/` builds bundles, provisions demo users and tests flows. **The bundle does not contain the complete interface.**

## Four files and references

| File | Declares | Required reference |
| --- | --- | --- |
| [manifest.json](../../examples/procurement/manifest.json) | Package `procurement`, model `request`, access roles | `request.workflow = purchase` |
| [forms.json](../../examples/procurement/forms.json) | `item`, `department`, `quantity`, `budget_band`, `reason`, `supplier`, `delivery_notes` | Form key equals model key `request` |
| [workflows.json](../../examples/procurement/workflows.json) | Flowable engine, XML resource and five task policies | Workflow key `purchase`, `xml_file=purchase.bpmn` |
| [purchase.bpmn](../../examples/procurement/purchase.bpmn) | Executable flow and timer | User task IDs equal task policy keys |

### manifest.json

```json
--8<-- "examples/procurement/manifest.json"
```

### forms.json

```json
--8<-- "examples/procurement/forms.json"
```

Here `quantity` is a string with choices, so send `"2"`, not an integer. `supplier` and `delivery_notes` are optional and may be omitted at creation. The buyer's edit role allows adding them later; PATCH still replaces the complete required payload.

### workflows.json

```json
--8<-- "examples/procurement/workflows.json"
```

### Roles and flow

```mermaid
flowchart LR
    A[Requester submits] --> B[Finance checks budget]
    B -->|budget_approve| C[Approver reviews]
    B -->|budget_reject| R[Rejected]
    C -->|approve| D[Buyer purchases]
    C -->|reject| R
    D -->|purchase| E[Approver accepts delivery]
    D -->|48 hours| F[Approver handles overdue]
    E -->|accept| G[Completed]
    F -->|close_overdue| G
    F -->|cancel| H[Cancelled]
```

Roles are `purchase_requester`, `purchase_finance`, `purchase_approver`, `purchase_buyer`. Every task forbids the starter from processing it. XML branch conditions reference `budget_approve`/`approve`, not outcomes `budget_approved`/`approved`. The purchase boundary timer is `PT48H`; demonstrating the normal path does not require waiting for it.

## Build and install

From the Core directory:

```powershell
python examples/procureflow/scripts/build_bundle.py
python scripts/packages.py validate examples/procureflow/package
python scripts/packages.py install examples/procureflow/package
```

The build script creates `examples/procureflow/web/public/procurement.bundle.json`, replacing `xml_file` with `xml`. Set `DXOS_TOKEN` to the correct tenant admin's access token before CLI use. Submit the bundle to `POST /api/apps/packages`; a UI upload calls that same API.

The docs include an [equivalent downloadable bundle](../../examples/procurement/bundle.json), checked against the four files in CI. Rebuild after changing XML/form/manifest and increment the version before installing changed content over an existing revision.

## Run the UI and verify

Follow the example README for local demo account setup, installation, `npm ci` and `npm run dev`. Setup changes demo accounts through Keycloak; do not casually run it against production. Configure portal redirect URIs, origins and CORS. Core remains headless.

Test submission → budget approval → approval → buyer updates supplier/delivery fields and confirms purchase → acceptance → history. Also test rejection, self-approval denial, cross-tenant access denial and preserving old cases after disable. See [runtime API](runtime-api.md).

## Scope of the example

The v1 package does not calculate taxes, aggregate line items, maintain inventory or call payment systems. `budget_band` is a declared choice rather than an accounting ledger. Implement more specialized logic in a [connected backend](connections.md) while reusing Core Identity, Data, Objects, Audit and Workflow.
