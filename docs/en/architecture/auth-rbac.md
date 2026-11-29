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

# OIDC Authentication & RBAC

<div class="oc-tldr" markdown="1">
<div class="oc-tldr-title">30-Second Overview</div>
When you sign in on Web or Android, **Keycloak** issues an anti-tamper **"digital ID card" (JWT Token)** signed with `RS256`.
On every request, **API Gateway** inspects that token to answer 4 questions:
1. **Who are you?** (`sub` → `X-DXOS-User`)
2. **Which city/tenant do you belong to?** (`tenant_id` → `X-DXOS-Tenant`, default `demo`)
3. **What permissions do you have?** (`roles` → `X-DXOS-Roles`)
4. **If you are an officer, which unit?** (`unit_id` → `X-DXOS-Unit`)
</div>

---

## 1. Three Login Flows (OIDC Clients)

Inside Keycloak's `dxos` realm, the platform separates 3 client types (`azp`):

| Client ID (`azp`) | Used By | Security Mechanism | API Access Scope |
| --- | --- | --- | --- |
| `dxos-web` | Web users (`opencity-frontend`) | Authorization Code + PKCE (`S256`) | Only `/api/opencity/*` |
| `dxos-mobile` | Android users (`opencity-mobile`) | `AppAuth` + PKCE (`opencity://auth`), tokens stored in `Android Keystore` | Only `/api/opencity/*` |
| `dxos-cli` | Test scripts (`smoke.py`, `smoke_app.py`) | Service / Direct Token | Allowed to call `/api/data/*` and `/api/workflow/*` |

!!! tip "Citizen Self-Registration (`prompt=create`)"
    Both Web and Android provide a **Register New Account** button. When a citizen self-registers on Keycloak, the system automatically assigns the `citizen` role and places them under the default `demo` tenant.

---

## 2. Token Verification Pipeline at API Gateway

Every request sent to the Gateway (`http://localhost:8000`) passes through strict validation in `dxos-core/gateway/app/main.py`:

<div class="oc-steps" markdown="0">
  <div class="oc-step">
    <div class="oc-step-num">1</div>
    <h4>Check Bearer Header</h4>
    <p>Must include <code>Authorization: Bearer &lt;token&gt;</code>. Missing or malformed headers are rejected immediately with <strong>401</strong>.</p>
  </div>
  <div class="oc-step">
    <div class="oc-step-num">2</div>
    <h4>Verify RS256 Signature</h4>
    <p>Fetches public keys (JWKS) from Keycloak to verify token integrity, expiration (<code>exp</code>), issuer (<code>iss</code>), and audience (<code>aud</code>).</p>
  </div>
  <div class="oc-step">
    <div class="oc-step-num">3</div>
    <h4>Validate Client (azp)</h4>
    <p>Token must originate from an allowed client (<code>dxos-web</code>, <code>dxos-mobile</code>, <code>dxos-cli</code>). Otherwise returns <strong>403</strong>.</p>
  </div>
  <div class="oc-step">
    <div class="oc-step-num">4</div>
    <h4>Bind Tenant &amp; Unit</h4>
    <p>Reads <code>tenant_id</code> (defaults to <code>demo</code> if absent) and validates <code>unit_id</code> format to prevent header injection.</p>
  </div>
</div>

---

## 3. Trusted Internal Headers (`X-DXOS-*` & `X-Internal-Secret`)

After validation, the Gateway **strips any client-supplied headers** and attaches 5 trusted headers before forwarding to `opencity-backend`:

| Header | Meaning | Example Value |
| --- | --- | --- |
| `X-DXOS-User` | Authenticated user identifier | `alice` or `anonymous` |
| `X-DXOS-Tenant` | Municipality / organization ID | `demo` |
| `X-DXOS-Unit` | Assigned department/unit (for officers) | `infrastructure`, `environment` |
| `X-DXOS-Roles` | User's assigned role list | `citizen` or `reports_dispatcher` |
| `X-Internal-Secret` | Shared internal secret between Gateway and Backend | Secret string from `.env` |

!!! danger "Preventing Gateway Bypass"
    All internal services (`data`, `workflow`, `opencity-backend`) verify `X-Internal-Secret` using `hmac.compare_digest`. Direct requests bypassing the Gateway are rejected immediately with `403`.

---

## 4. Public Unauthenticated Endpoints (Public GET Allowlist)

So citizens can open the Web/App to view air quality maps, search bus routes, or look up hotlines **without signing in first**, the Gateway exposes a **Public GET Allowlist**:

- **Bulletins & Hotlines**: `GET /bulletins`, `GET /bulletins/{id}`, `GET /hotlines`
- **Air Quality**: `GET /air-quality/summary`, `GET /air-quality/stations`, `GET /air-quality/stations/{id}`
- **Transit & Parking**: `GET /bus/routes`, `GET /bus/stops`, `GET /bus/find`, `GET /bus/walk-route`, `GET /parking`
- **Maps & Public Facilities**: `GET /wards`, `GET /wards/{id}`, `GET /tourism`, `GET /facilities`

All **write operations** (`POST`, `PUT`, `PATCH`, `DELETE`) and **personal endpoints** (`/reports`, `/notifications`, `/appointments`, `/me/capabilities`) **require authentication**.

---

## 5. Unit-Scoped Officer Access (`unit_id`)

During field report handling, visibility is strictly enforced by role and unit:

| Role | Visible Reports | Allowed Actions |
| --- | --- | --- |
| **Citizen (`citizen`)** | Only their own submitted reports | Create new reports, track resolution progress |
| **Dispatcher (`reports_dispatcher`)** | **All** reports within the `tenant` | View AI triage suggestions, assign `unit_id` and SLA `due_at` |
| **Unit Operator (`reports_operator`)** | **Only** reports currently assigned to their `unit_id` | Accept, update progress, request unit transfer, or resolve |
| **Administrator (`admin`)** | Entire platform | Full governance on `/admin` and all modules |

> When a Dispatcher transfers a report from *Infrastructure* to *Environment*, the *Infrastructure* team **immediately loses read access** to that report.
