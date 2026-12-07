<!--
  SPDX-FileCopyrightText: 2026 HouHackathon-CHP
  SPDX-License-Identifier: Apache-2.0
-->

# Local Stack Setup

Step-by-step guide to running the complete ecosystem — **DX-OS Core**, **OpenCity Backend**, **OpenCity AI**, **OpenCity Frontend**, and **OpenCity Mobile** — on your local machine.

!!! tip "Fastest: build everything with one command"
    You only need **git** and **Docker Compose 2.20+**. The script clones `dxos-core`, `opencity-backend`, `opencity-ai` and `opencity-frontend` side by side, then starts the core, backend, AI and web at <http://localhost:3000>.

    ```sh
    # Linux / macOS
    curl -fsSL https://raw.githubusercontent.com/HouHackathon-CHP/dxos-core/main/scripts/bootstrap.sh | sh
    ```

    ```powershell
    # Windows PowerShell
    irm https://raw.githubusercontent.com/HouHackathon-CHP/dxos-core/main/scripts/bootstrap.ps1 | iex
    ```

    The sections below explain each step if you prefer to assemble or run the parts yourself.

!!! abstract "Summary: 6 steps (about 15–25 minutes; the first run downloads Docker images)"
    1. Install Docker, Python 3.10+, Node.js 20+ (and Android Studio for the app) → section 1.
    2. Create `dxos-core/.env` from the template → section 2.
    3. `docker compose ... up --build -d`, then run the two bootstrap scripts → section 3.
    4. **Verify the stack** with the checklist → section 3.1.
    5. `npm ci && npm run dev` for the Web Portal → section 5.
    6. (Optional) `adb reverse`, then Run the Android app → section 6.

---

## 1. System Requirements

| Component | Minimum Version | Purpose |
| --- | --- | --- |
| **Docker** | Docker Desktop / Docker Engine (Linux containers) | Runs `dxos-core`, `opencity-backend`, `opencity-ai` |
| **Python** | `3.10+` (`3.12` recommended) | Runs bootstrap scripts (`smoke.py`, `smoke_app.py`) & tests |
| **Node.js** | `20+` (with `npm`) | Builds & runs `opencity-frontend` |
| **Android Studio & JDK** | JDK `21`, Gradle `8.11.1` | Builds & runs `opencity-mobile` (optional) |

Place all repositories side by side under the same root directory:

```text
HouHackathon-CHP/
├── dxos-core/
├── opencity-backend/
├── opencity-ai/
├── opencity-frontend/
├── opencity-mobile/
└── opencity-documents/
```

---

## 2. Configure Core Environment Variables

Create `.env` from the template inside `dxos-core`:

=== "Windows (PowerShell)"

    ```powershell
    Copy-Item dxos-core\.env.example dxos-core\.env
    ```

=== "Linux / macOS (Bash)"

    ```bash
    cp dxos-core/.env.example dxos-core/.env
    ```

Open `dxos-core/.env` and update the local passwords. To enable live air quality synchronization from the international WAQI monitoring network (`api.waqi.info`), add:

```env
WAQI_API_TOKEN=<your_waqi_token>
```

!!! note "When `WAQI_API_TOKEN` is not set"
    If `WAQI_API_TOKEN` is left empty, the system automatically seeds all **7 default Hanoi stations** for tenant `demo` with baseline metrics so the UI and maps work out of the box.

---

## 3. Start the Backend Stack (Docker Compose)

Run the combined `dxos-core/compose.yaml` and `opencity-backend/compose.stack.yaml` from the `opencity-backend` directory:

=== "Windows (PowerShell)"

    ```powershell
    cd opencity-backend
    docker compose --env-file ..\dxos-core\.env -f ..\dxos-core\compose.yaml -f compose.stack.yaml up --build -d
    ```

=== "Linux / macOS (Bash)"

    ```bash
    cd opencity-backend
    docker compose --env-file ../dxos-core/.env -f ../dxos-core/compose.yaml -f compose.stack.yaml up --build -d
    ```

Check container status until all services reach `Up` / `healthy`:

```bash
docker compose --env-file ../dxos-core/.env -f ../dxos-core/compose.yaml -f compose.stack.yaml ps
```

Once the stack is ready, run the account and sample data bootstrap scripts (these scripts are *idempotent* and safe to re-run):

```powershell
# 1. Create sample users & configure Keycloak tenant_id mapper + self-registration
python ..\dxos-core\scripts\smoke.py

# 2. Provision 17 OpenCity officer/citizen accounts and test APIs
python scripts\smoke_app.py

# 3. (Optional) Seed 5 sample SLA report records on the Hanoi map
python scripts\seed_dashboard_demo.py
```

### 3.1. Verify the stack is ready

Run `docker compose ... ps`. The legacy example below lists eight basic services; current Compose also starts `flowable` and `clamav`, plus Web in the full stack. Use `docker compose ... config --services` to list the complete set and check readiness; eight is not the required service count.

```text
NAME                           SERVICE            STATUS                 PORTS
dxos-core-data-1               data               Up
dxos-core-gateway-1            gateway            Up                     0.0.0.0:8000->8000/tcp
dxos-core-identity-1           identity           Up                     0.0.0.0:8081->8080/tcp
dxos-core-object-store-1       object-store       Up
dxos-core-opencity-ai-1        opencity-ai        Up
dxos-core-opencity-backend-1   opencity-backend   Up
dxos-core-postgres-1           postgres           Up (healthy)
dxos-core-workflow-1           workflow           Up
```

Then try these. The last column is the expected result:

| Open / run | Expected | If different |
| --- | --- | --- |
| `curl http://localhost:8000/health` | `{"status":"ok","service":"gateway"}` | Gateway is down: `docker compose logs gateway` |
| `curl http://localhost:8081/realms/dxos/.well-known/openid-configuration` | OIDC JSON, HTTP `200` | Keycloak is still starting (1–2 minutes on first run); wait and retry |
| Open `http://localhost:8000/api/opencity/docs` in a browser | The Swagger page below | See *503 opencity is unavailable* under Troubleshooting |

<figure markdown>
  ![OpenCity Domain API Swagger](../../assets/screens/api-swagger.jpg)
  <figcaption>The backend Swagger page. Use **Authorize** (top right) to paste an access token for endpoints that need sign-in.</figcaption>
</figure>

!!! note "`401 Bearer token required` is normal"
    Calling `GET /api/opencity/health` without a token returns `{"detail":"Bearer token required"}`. That is the Gateway protecting the API as designed, **not an error**.

---

## 4. Start the AI Service (`opencity-ai`) — Optional Standalone

When running via `compose.stack.yaml`, `opencity-ai` can attach to the internal Docker network or run standalone for local development:

```bash
cd opencity-ai
python -m venv .venv
source .venv/bin/activate  # Or .venv\Scripts\activate on Windows
pip install -r requirements.txt -r requirements-dev.txt
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

---

## 5. Start the Web Portal (`opencity-frontend`)

```powershell
cd ..\opencity-frontend
Copy-Item .env.example .env.local
npm ci
npm run check:catalog
npm run check:licenses
npm run dev
```

Access the local endpoints:
- **Web Portal:** `http://localhost:3000` (Official production portal at [https://opencity.id.vn/](https://opencity.id.vn/))
- **API Gateway & Swagger Docs:** `http://localhost:8000/api/opencity/docs`
- **Keycloak Admin Console:** `http://localhost:8081`

<figure markdown>
  ![Web Portal running locally](../../assets/screens/web-dashboard.jpg)
  <figcaption>The Web Portal at `localhost:3000`. If you see this, the frontend and backend are connected.</figcaption>
</figure>

Click **Đăng nhập** (Sign in, top right) to reach Keycloak, then use an account from [section 7](#7-17-test-accounts-by-role):

<figure markdown>
  ![DX-OS sign-in page](../../assets/screens/keycloak-login.jpg)
  <figcaption>The DX-OS sign-in page. No account yet? Click **Register**.</figcaption>
</figure>

!!! warning "OIDC Login Hostname Note"
    Always access the portal via `http://localhost:3000` (do not use `127.0.0.1`) because `localhost:3000` is the registered origin in Keycloak `dxos-web` and Gateway `CORS_ORIGINS`.

---

## 6. Connect the Android Emulator (`opencity-mobile`)

Forward host ports so the Android device or Emulator can reach Keycloak (`:8081`) and API Gateway (`:8000`):

```powershell
$adb = "$env:LOCALAPPDATA\Android\Sdk\platform-tools\adb.exe"
& $adb reverse tcp:8081 tcp:8081
& $adb reverse tcp:8000 tcp:8000
```

Then open `opencity-mobile` in Android Studio and click **Run** (or run `./gradlew.bat :app:installDebug`).

---

## 7. 17 Test Accounts by Role

Corresponding passwords are defined in `dxos-core/.env`:

| Account | Password Env Variable | Role (`role`) | Access Scope |
| --- | --- | --- | --- |
| `dxos-citizen` | `DEMO_CITIZEN_PASSWORD` | `citizen` | Submit reports, book appointments, surveys, admin & business feedback |
| `dxos-admin` | `DEMO_ADMIN_PASSWORD` | `admin` | Full `/admin` governance and all modules |
| `dxos-dispatcher` | `DEMO_DISPATCHER_PASSWORD` | `reports_dispatcher` | Triage reports, assign units & monitor SLA Dashboard |
| `dxos-reports` | `DEMO_REPORTS_PASSWORD` | `reports_operator` | Handle infrastructure reports (`unit_id=infrastructure`) |
| `dxos-reports-environment` | `DEMO_REPORTS_ENVIRONMENT_PASSWORD` | `reports_operator` | Handle environment reports (`unit_id=environment`) |
| `dxos-air-quality` | `DEMO_AIR_QUALITY_PASSWORD` | `air_quality_operator` | Manage monitoring stations, WAQI sync & pollution alerts |
| `dxos-digital-ward` | `DEMO_DIGITAL_WARD_PASSWORD` | `digital_ward_operator` | Manage ward profiles & 126-ward map |
| `dxos-bus-search` | `DEMO_BUS_SEARCH_PASSWORD` | `bus_operator` | Manage bus routes and stops |
| `dxos-bulletins` | `DEMO_BULLETINS_PASSWORD` | `bulletins_operator` | Publish news & area alerts |
| `dxos-surveys` | `DEMO_SURVEYS_PASSWORD` | `surveys_operator` | Create & aggregate citizen surveys |
| `dxos-appointments` | `DEMO_APPOINTMENTS_PASSWORD` | `appointments_operator` | Open time slots & process citizen appointments |
| `dxos-administrative-feedback` | `DEMO_ADMINISTRATIVE_FEEDBACK_PASSWORD` | `admin_feedback_operator` | Handle administrative procedure feedback |
| `dxos-business-feedback` | `DEMO_BUSINESS_FEEDBACK_PASSWORD` | `business_feedback_operator` | Handle business petitions |
| `dxos-hotlines` | `DEMO_HOTLINES_PASSWORD` | `hotlines_operator` | Manage hotline directory |
| `dxos-communications` | `DEMO_COMMUNICATIONS_PASSWORD` | `communications_operator` | Manage communication channels |
| `dxos-community` | `DEMO_COMMUNITY_PASSWORD` | `community_operator` | Manage community groups |
| `dxos-social-feedback` | `DEMO_SOCIAL_FEEDBACK_PASSWORD` | `social_feedback_operator` | Manage social feedback |

---

## 8. Troubleshooting

??? question "Error `401 Invalid access token` or Keycloak redirect fails"
    - Verify you are accessing `http://localhost:3000` (not `127.0.0.1:3000`).
    - Ensure the `identity` (Keycloak) container is `healthy` before signing in.
    - Re-run `python ..\dxos-core\scripts\smoke.py` to sync the `tenant_id` mapper and `dxos-web` client config.

??? question "Error `503 opencity is unavailable` from API Gateway"
    - Check that `opencity-backend` is running cleanly without import errors:
      `docker compose logs -f opencity-backend`
    - Confirm `EXTRA_UPSTREAMS` on the Gateway points to `http://opencity-backend:8000`.

??? question "126 wards or bus stops map has empty data"
    - Ensure `data/wards_boundaries.geojson` and `data/bus_osm.geojson` exist inside `opencity-backend` and are readable by the container.
    - On the first request to `GET /api/opencity/wards` or `GET /api/opencity/bus/stops`, the backend automatically seeds the data into SQLite.

??? question "The page spins on "Đang tải dữ liệu đô thị…" forever"
    - The first `npm run dev` load compiles many modules and can take 20–40 seconds. Wait, or use `npm run build && npm run preview`.
    - Open DevTools (F12) → *Network*. Red requests to `localhost:8000` or `localhost:8081` mean the stack is not ready; recheck section 3.1.

??? question "Keycloak says `Invalid parameter: redirect_uri`"
    - You opened the web app on an origin other than `http://localhost:3000` (for example port 4173 from `vite preview`, or `127.0.0.1`). The `dxos-web` client only accepts registered redirects.
    - Re-run `python ..\dxos-core\scripts\smoke.py`, or add the origin under *Valid redirect URIs* of client `dxos-web` in Keycloak Admin (`http://localhost:8081`).

??? question "The Android app cannot connect, or sign-in loops"
    - Re-run `adb reverse tcp:8081 tcp:8081` and `adb reverse tcp:8000 tcp:8000`. Both must be repeated after every emulator restart.
    - Check `GATEWAY_URL` and `IDENTITY_URL` in `local.properties` (see [Android app](../modules/mobile-app.md)).

??? question "Gradle fails with only `What went wrong: 25.0.2`"
    Gradle `8.11.1` cannot run on JDK 25. Point `JAVA_HOME` to JDK 21 for that session:
    `$env:JAVA_HOME = "C:\Users\<you>\.jdks\jbr-21.0.11"` then `.\gradlew.bat assembleDebug`.

??? question "The map does not zoom to my location"
    - Browsers only allow geolocation on `https://` or `localhost`; allow the permission prompt.
    - Desktops have no GPS; wifi positioning can be tens to hundreds of metres off. Try a phone, or Chrome DevTools → *More tools → Sensors → Location*.

??? question "Port 3000, 8000 or 8081 is already in use"
    - Windows: `netstat -ano | findstr :3000`, then `taskkill /PID <pid> /F`.
    - Linux/macOS: `lsof -i :3000`, then `kill <pid>`.

## Isolated BPMN and apps stack

From `dxos-core`, with sibling backend/frontend checkouts containing the runtime integration:

```powershell
docker compose --env-file .env.example -p dxos-pnp-test -f compose.yaml -f compose.pnp-test.yaml -f compose.integration-test.yaml up --build -d
python scripts/smoke_full_stack.py
```

Web: `http://localhost:18300/apps`; Gateway: `18000`; Keycloak: `18081`. The smoke script provisions demo users and test data. This overlay disables AI. Use `localhost` consistently for OIDC. See [Integration](../architecture/application-integration.md) for package installation.
