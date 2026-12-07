<!-- SPDX-FileCopyrightText: 2026 HouHackathon-CHP
SPDX-License-Identifier: Apache-2.0 -->

# Integrating an application with DX-OS

## Two supported approaches

- Use declarative packages and `/apps` for forms, cases, roles and approval tasks.
- Build a separate backend/UI for maps, simulation, payments, custom algorithms or specialized persistence. Reuse the core APIs as needed.

Both approaches can coexist. The application is not required to express every feature in a manifest.

## Existing equipment-repair example

`dxos-core/packages/equipment-repair-bpmn/` contains `manifest.json` (identity, version, models, roles), `forms.json` (equipment and problem), `workflows.json` (task policy and XML reference), and `repair.bpmn`.

The process assigns work, splits technical and safety reviews, joins them and starts repair. Its 30-second demonstration timer escalates repair to a supervisor. The leave-request package demonstrates approval/rejection and no-self-approval.

From `dxos-core`, with the isolated stack running and a tenant administrator access token in `DXOS_TOKEN`:

```powershell
python scripts/packages.py --url http://localhost:18000/api/apps validate packages/equipment-repair-bpmn
python scripts/packages.py --url http://localhost:18000/api/apps install packages/equipment-repair-bpmn
python scripts/packages.py --url http://localhost:18000/api/apps list
```

The CLI embeds XML in the API bundle. Administrators can also select the JSON and BPMN files in the `/apps` installer, validate and install. Provision/assign roles separately in Keycloak; installation does not grant account permissions.

Create cases through `POST /api/apps/packages/{id}/models/{model}/cases` with `{"payload": {...}}`. The runtime validates fields, roles and tenant and starts the process. Use `Idempotency-Key` for creation retries. Cases pin the installed package version. Changed package content requires a new version. Disabling stops new cases and preserves existing work; full uninstall/data deletion is not implemented.

Forms support string, integer, number, boolean and string choices. Arbitrary relational schemas, a visual modeler, file-upload fields in the generic form, and executable plugins are not implemented. BPMN uses a restricted grammar and rejects arbitrary scripts, service tasks and extensions. A separate backend can still use the Data API for attachments.

## Coded traffic application

Keep simulation, maps, domain rules and specialized persistence in a separate application. Deploy its backend inside the trusted network, provision identity/roles, validate the internal secret and enforce tenant/role checks at each endpoint. Reuse Data/Workflow APIs where appropriate.

Add an upstream mapping while preserving existing services:

```yaml
EXTRA_UPSTREAMS: '{"opencity":"http://opencity-backend:8000","traffic":"http://traffic-backend:8000"}'
```

Apply the new Gateway configuration; `/api/traffic/...` routes to the new backend. `apps`, `data` and `workflow` are reserved. Add a UI route or reviewed catalog link and build/deploy that application. This is deployment-time registration, not automatic service discovery. An SDK, runtime service registry and event/service-task connectors are future work.

See [Architecture](overview.md) and [Local setup](../getting-started/local-setup.md).
