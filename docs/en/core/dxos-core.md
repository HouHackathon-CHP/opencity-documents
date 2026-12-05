<!--
  Copyright 2026 HouHackathon-CHP

  Licensed under the Apache License, Version 2.0 (the "License");
  you may not use this file except in compliance with the License.
  You may obtain a copy of the License at

      http://www.apache.org/licenses/LICENSE-2.0

  Unless required by applicable law or agreed to in writing, software
  distributed under the License is distributed on an "AS IS" BASIS,
  WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
  See the License for the specific language governing permissions and
  limitations under the License.
-->

# DX-OS Core (`dxos-core`)

<div class="oc-tldr" markdown="1">
<div class="oc-tldr-title">30-Second Overview</div>
Think of `dxos-core` as the **shared foundation engine** orchestrated by Docker Compose. It handles 5 essential capabilities every digital platform needs:
1. **Keycloak (`identity`)**: Account management & SSO login.
2. **API Gateway (`gateway`)**: Single security checkpoint.
3. **Data Service + SeaweedFS (`data`)**: JSON record & media object storage.
4. **Workflow Engine (`workflow`)**: State machine transitions (New → In Progress → Resolved).
5. **Insight Service (`insight`)**: Fast text classification hints.
</div>

---

## 1. Six Core Components in `dxos-core`

| Service | Technology | Port | Storage | Responsibility |
| --- | --- | --- | --- | --- |
| **Identity (SSO)** | Keycloak `26.4.0` | Public `:8081` | PostgreSQL (`dxos_identity`) | Manages users, `dxos` realm, OIDC + PKCE, and role groups |
| **API Gateway** | FastAPI + PyJWT | Public `:8000` | Stateless | Single entry point, `RS256` JWT verification, CORS, Public GET, `X-DXOS-*` injection |
| **Data Service** | FastAPI + SQLAlchemy + boto3 | Internal `:8000` | PostgreSQL (`dxos_data`) + S3 | Tenant-isolated JSON records, audit logs, and file attachments |
| **Object Storage** | SeaweedFS `4.48` | Internal `:8333` | Volume `seaweedfs_data` | Stores field photos and attachments in the `dxos-objects` bucket |
| **Workflow Engine** | FastAPI + SQLAlchemy | Internal `:8000` | PostgreSQL (`dxos_workflow`) | Executes JSON-defined state machines (`definitions/report-handling.json`) |
| **Insight Service** | FastAPI + Python stdlib | Internal `:8000` | Stateless | Fast triage hints via Naive Bayes + TF-IDF cosine similarity |

---

## 2. Attaching Domain Backends (`EXTRA_UPSTREAMS`)

To route `/api/opencity/...` requests to `opencity-backend`, the Gateway uses `EXTRA_UPSTREAMS`:

```yaml
gateway:
  environment:
    EXTRA_UPSTREAMS: '{"opencity":"http://opencity-backend:8000"}'
```

- Service names must match `^[a-z][a-z0-9_-]{0,31}$` and cannot collide with `data` or `workflow`.
- When a client calls `GET /api/opencity/wards`, the Gateway authenticates the request and forwards it to `GET http://opencity-backend:8000/wards`.

---

## 3. Public Route Configuration (`PUBLIC_GET_ROUTES`)

The Gateway validates this configuration strictly on startup:
- Applies only to services registered in `EXTRA_UPSTREAMS` (never allows public access to `data` or `workflow`).
- Supports `{id}` path parameters (e.g., `bulletins/{id}`, `wards/{id}`).

```json
{
  "opencity": {
    "tenant": "demo",
    "paths": [
      "bulletins",
      "bulletins/{id}",
      "hotlines",
      "air-quality/summary",
      "air-quality/stations",
      "air-quality/stations/{id}",
      "bus/routes",
      "bus/stops",
      "bus/find",
      "bus/walk-route",
      "tourism",
      "facilities",
      "parking",
      "wards",
      "wards/{id}"
    ]
  }
}
```

---

## 4. Workflow Engine Lifecycle (`report-handling`)

The diagram below shows the valid state transitions enforced by the `workflow` service:

```mermaid
stateDiagram-v2
    [*] --> submitted: Citizen submits report
    submitted --> assigned: Dispatcher assigns unit_id & due_at
    assigned --> in_progress: Unit operator clicks Accept
    in_progress --> transfer_requested: Request transfer to another unit
    transfer_requested --> assigned: Dispatcher approves transfer
    transfer_requested --> in_progress: Dispatcher rejects transfer
    in_progress --> resolved: Resolution completed
    resolved --> [*]
```

Every transition writes an immutable audit record to PostgreSQL (`dxos_workflow`) capturing actor, timestamp, and notes.

## 5. Read the core like you are asking for directions

| You are stuck | Look at |
| --- | --- |
| Sign-in works on the web but the app has the wrong address | Keycloak, realm `dxos`, port `8081`. The web must be `localhost:3000`. A debug app must reverse `8081` |
| The API returns 401 | The JWT is missing or expired. Looking at public data needs no token. Sending does |
| The API returns 403 even after sign-in | The role is wrong, or the call skipped the gateway and has no `X-Internal-Secret` |
| A report photo does not show | SeaweedFS, bucket `dxos-objects`. The file lives in the object store. The record only keeps the path |
| An officer cannot see a case | The workflow and `unit_id`. A unit that was not assigned cannot read it |
| You want another service on the same port 8000 | Add a key in `EXTRA_UPSTREAMS`, then call only `/api/<key>/...` |

The core does not know what a power pole or a bus is. It knows people, files, and status. The city-specific part lives in the backend.

[Read the system, simply](../guide/plain-language.md) puts this core in its place among the five repositories.
