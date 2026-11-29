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

# 3-Layer & AI Architecture

<div class="oc-tldr" markdown="1">
<div class="oc-tldr-title">30-Second Overview</div>
Think of the entire platform like a **well-run restaurant**:
- **Layer 3 (Web & Mobile)** is the *menu and dining table* where guests (citizens) interact.
- **Layer 1 — Edge (`Keycloak` & `Gateway`)** is *security & reception*: verifies your entry pass, identifies your city, and routes you safely.
- **Layer 2 (`opencity-backend` & `opencity-ai`)** is the *kitchen*: executes urban domain workflows, understands Vietnamese text/speech, and computes routes.
- **Layer 1 — Core Storage (`Data`, `Workflow`)** is the *pantry and ledger*: securely stores photos, records, and immutable audit history.
</div>

---

## 1. System Diagram & Network Boundaries

```mermaid
flowchart TB
    subgraph Clients["Layer 3 — End-User Applications (Direct User Access)"]
        WEB["opencity-frontend\nWeb Portal (React 19 + MapLibre GL)"]
        MOB["opencity-mobile\nAndroid App (Kotlin + Compose)"]
    end

    subgraph Edge["Layer 1 — Security Edge (Publicly Exposed Ports)"]
        KC["Keycloak 26.4 (:8081)\nIdentity & Token Issuer (OIDC + PKCE)"]
        GW["API Gateway (:8000)\nJWT Verification & Routing"]
    end

    subgraph Domain["Layer 2 — Civic Domain & AI (Internal Network Only)"]
        API["opencity-backend\nFastAPI + SQLite + WAQI / OSM"]
        AI["opencity-ai\nPhoBERT Multi-Task + Wav2Vec2 ASR"]
    end

    subgraph Core["Layer 1 — Core Internal Services (Internal Network Only)"]
        DATA["Data Service\nPostgreSQL 16 + SeaweedFS S3"]
        WF["Workflow Service\nJSON State Machine"]
        INS["Insight Service\nFast Text Classification"]
    end

    WEB & MOB -->|1. Sign in for token| KC
    WEB & MOB -->|2. Send request with token| GW
    GW -->|3. Verify signature| KC
    GW -->|4. Forward to domain API| API
    API -->|5. Request AI analysis| AI
    API -->|6. Persist data & state| DATA & WF
    API -->|Fast triage hint| INS
```

---

## 2. Responsibilities & Boundaries per Layer

To keep the codebase clean and maintainable, each layer enforces strict rules:

| Layer | Repository | Responsibilities | Strictly **FORBIDDEN** |
| --- | --- | --- | --- |
| **Layer 1 · Core Platform** | `dxos-core` | SSO login, JWT verification, JSON record persistence, S3 media storage, workflow state transitions | **Must not contain** OpenCity-specific terms or domain rules (e.g., "pothole", "bus", "AQI") |
| **Layer 2 · Civic Domain** | `opencity-backend` | SLA report orchestration, WAQI sync, 126-ward GeoJSON, OSM buses, civic services, appointments | **Must not expose** ports directly to the public; all requests must pass through the Gateway |
| **Layer 2 · AI Engine** | `opencity-ai` | Unit triage, urgency scoring, GPS duplicate detection, Vietnamese speech-to-text | Must not hold long-term user state directly |
| **Layer 3 · Clients** | `opencity-frontend`, `opencity-mobile` | 2D/3D maps, forms, citizen & officer dashboards | Must never hold `client_secret` or call internal DBs/services directly |

---

## 3. Three Core Security Principles

### 3.1. Single API Entry Point
From the public Internet, users and browsers **only see** the Web Portal, Keycloak (`:8081`), and API Gateway (`:8000`). All databases (`PostgreSQL`, `SQLite`), object storage (`SeaweedFS`), `opencity-backend`, and `opencity-ai` remain isolated inside the internal Docker network.

### 3.2. Anti-Spoofing (`X-DXOS-*` & `X-Internal-Secret`)
If an attacker tries to forge headers such as `X-DXOS-Roles: admin` from a browser:
1. **API Gateway** **strips** all incoming `X-DXOS-*` headers from external clients.
2. The Gateway cryptographically verifies the `RS256` JWT from Keycloak, extracts the authentic roles, and injects trusted `X-DXOS-*` headers alongside `X-Internal-Secret`.
3. `opencity-backend` and core services only accept requests whose `X-Internal-Secret` matches exactly; otherwise they reject with `403`.

### 3.3. Blocking Direct Core Access
Web browsers (`dxos-web`) and mobile apps (`dxos-mobile`) may only call `/api/opencity/...`. Any direct attempt to call `/api/data/...` or `/api/workflow/...` is immediately blocked by the Gateway with `403`.

---

## 4. Multi-City Scaling (Multi-Tenancy)

Because Layer 1 (`dxos-core`) is decoupled from Layer 2 (`opencity-backend`), deploying to a new municipality (e.g., Da Nang or Ho Chi Minh City) requires:
- No new core installation — simply provision a new `tenant_id` in Keycloak.
- All reports, notifications, and appointments are automatically isolated by `X-DXOS-Tenant`; one city cannot see another city's data.
- Adding a new vertical application alongside OpenCity (e.g., Smart Agriculture) only requires registering it in the Gateway's `EXTRA_UPSTREAMS`.
