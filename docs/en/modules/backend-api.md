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

# Backend Domain API (`opencity-backend`)

<div class="oc-tldr" markdown="1">
<div class="oc-tldr-title">30-Second Overview</div>
`opencity-backend` is the **civic domain orchestration hub** of OpenCity. It receives Gateway-verified requests and coordinates **DX-OS Core**, **Vietnamese AI**, **open geospatial data (GeoJSON)**, and **international WAQI air quality stations**.

- Interactive local API docs (when running locally):
  - **Swagger UI:** `http://localhost:8000/api/opencity/docs`
  - **ReDoc:** `http://localhost:8000/api/opencity/redoc`
</div>

---

## 1. 4-Layer Source Structure

```text
opencity-backend/
├── app/
│   ├── api/routes/       # HTTP request handlers & role enforcement
│   ├── schemas/          # Request/response contracts (Pydantic v2)
│   ├── services/         # Domain logic: SLA, WAQI sync, OSM bus routing
│   ├── repositories/     # SQLite & DX-OS Core Data/Workflow clients
│   └── main.py           # FastAPI bootstrap & startup data seeding
├── data/
│   ├── wards_boundaries.geojson  # 126 Hanoi ward/commune boundaries
│   ├── bus_osm.geojson           # 184 routes & 5,052 OSM bus stops
│   └── tourism_osm.geojson       # Tourism & heritage POI data
├── scripts/              # 17-role provisioning, smoke tests & demo seeding
└── tests/                # pytest suite
```

---

## 2. Domain Modules in Detail

=== "Field Reports & SLA"

    1. **Citizen Report Submission**: Uploads up to `10 MB` images (validated JPEG/PNG/WebP) with GPS coordinates. Media is stored in SeaweedFS S3, records in `data`, and `report-handling` workflow is initialized.
    2. **AI Triage Suggestions**: `/reports/{id}/triage-suggestion` combines `insight` and `opencity-ai` to rank target units (`infrastructure`, `environment`, `transport`, `intake`) and flag GPS duplicates.
    3. **Dispatching & `unit_id` Isolation**:
       - `reports_dispatcher` assigns the target unit and `due_at` SLA deadline.
       - `reports_operator` sees only their unit's queue and executes `/accept`, `/progress`, `/transfer-request`, or `/actions/resolve`.
    4. **SLA Dashboard (`/reports/dashboard`)**: Real-time breakdown of submitted, in-progress, due-within-24h, and overdue reports.

=== "Air Quality Monitoring (WAQI)"

    - **7 Default Hanoi Stations**: Automatically provisions `HN-CAUGIAY`, `HN-HADONG`, `HN-HOANKIEM`, `HN-KIMLIEN`, `HN-LONGBIEN`, `HN-MYDINH`, and `HN-TAYHO` for tenant `demo`.
    - **Live Sync from `api.waqi.info`**:
      - Queries WAQI by station GPS coordinates for VN-AQI, PM<sub>2.5</sub>, PM<sub>10</sub>, temperature, humidity, CO, NO<sub>2</sub>, O<sub>3</sub>, and SO<sub>2</sub>.
      - Preserves `null` when a sensor metric is unavailable (never fabricates readings). Refreshes every 15 minutes or on demand via `POST /air-quality/sync`.
    - **Station Governance & Alerts**: Environment operators can add stations, toggle status (`active`, `maintenance`, `hidden`), and broadcast pollution alerts.

=== "126 Wards & OSM Transit"

    - **126 Hanoi Wards (`/wards`)**: Automatically seeds GeoJSON polygons and metadata (area, estimated population, office address, hotline) from `data/wards_boundaries.geojson` into `wards.sqlite3`.
    - **Bus & Walk Routing (`/bus/*`)**: Loads **184 routes and 5,052 stops** from `data/bus_osm.geojson`, supports direct/transfer route search (`/bus/find`), walk routing (`/bus/walk-route`), and CO<sub>2</sub> savings estimation.
    - **Parking, Tourism & Public Facilities**: Capacity, fees, 24/7 availability, heritage sites, hospitals, pharmacies, and schools.

=== "Civic Services & Community"

    - **Notifications (`/notifications`)**: Personal inbox with automatic deduplicated SLA due-soon and overdue reminders.
    - **Hotlines (`/hotlines`) & Bulletins (`/bulletins`)**: Support directory and geo-tagged public alerts.
    - **Surveys (`/surveys`) & Appointments (`/appointments`)**: Single-vote citizen surveys and slot-based appointment booking.
    - **Admin & Business Feedback**: Bidirectional tracking with full audit history.
    - **Communications, Community & Governance**: `/communications`, `/community/groups`, `/social-feedback`, `/digital-ward`, and `/admin/overview`.

---

## 3. Core API Quick Reference (Prefix `/api/opencity`)

| Group | Method & Path | Required Role | Description |
| --- | --- | --- | --- |
| **System** | <span class="oc-method oc-get">GET</span> `/health` | Public | Backend health check |
| **Capabilities** | <span class="oc-method oc-get">GET</span> `/me/capabilities` | Authenticated | Returns roles, `unit_id`, and allowed menu capabilities |
| **Reports** | <span class="oc-method oc-get">GET</span> <span class="oc-method oc-post">POST</span> `/reports` | Authenticated | List or create reports with photos & GPS |
| **Dispatch** | <span class="oc-method oc-post">POST</span> `/reports/{id}/assign` | `reports_dispatcher` / `admin` | Assign `unit_id` and SLA `due_at` |
| **Resolution** | <span class="oc-method oc-post">POST</span> `/reports/{id}/accept`, `/progress`, `/actions/resolve` | `reports_operator` | Update resolution progress scoped to `unit_id` |
| **SLA** | <span class="oc-method oc-get">GET</span> `/reports/dashboard` | `reports_dispatcher` / `admin` | Real-time SLA & unit workload metrics |
| **Air Quality** | <span class="oc-method oc-get">GET</span> `/air-quality/summary`, `/stations` | Public | Live VN-AQI & station telemetry |
| **AQI Sync** | <span class="oc-method oc-post">POST</span> `/air-quality/sync` | `air_quality_operator` / `admin` | Pull latest telemetry from WAQI |
| **Wards** | <span class="oc-method oc-get">GET</span> `/wards`, `/wards/{id}` | Public | 126 Hanoi ward metadata & GeoJSON boundaries |
| **Bus** | <span class="oc-method oc-get">GET</span> `/bus/routes`, `/bus/stops`, `/bus/find`, `/bus/walk-route` | Public | Bus directory & optimal route finder |
| **Civic** | <span class="oc-method oc-get">GET</span> <span class="oc-method oc-post">POST</span> `/appointments`, `/administrative-feedback`, `/business-feedback` | Authenticated | Appointments & civic/business feedback |

## 4. Read the API by file, not from memory

Each row above is one job. Each job lives in one file under `app/api/routes/`. If Swagger and this page disagree, **trust the file and the running Swagger**, then fix this page.

| File | The question a person is asking |
| --- | --- |
| `reports.py` | "I just sent this. Who has it, and is it late?" |
| `bulletins.py` | "What did the ward announce today?" |
| `hotlines.py` | "Who do I call?" |
| `air_quality.py` | "How is the air here?" |
| `bus_search.py` | "Which bus, and how far is the walk to the stop?" |
| `parking.py` | "Can I park nearby?" |
| `ward.py` | "Which ward am I standing in?" |
| `facilities.py` | "Where are the nearest school and clinic?" |
| `tourism.py` | "What is worth a stop nearby?" |
| `appointments.py` | "Can I book time with an officer?" |
| `administrative_feedback.py` | "This procedure was hard to finish." |
| `business_feedback.py` | "My business needs to petition." |
| `surveys.py` | "How do I answer this form?" |
| `community.py` | "What did the neighborhood group post?" |
| `social_feedback.py` | "What are people discussing?" |
| `notifications.py` | "Is there new mail for me?" |
| `admin.py` | "I am an admin. What can I change?" |
| `digital_ward.py` | "Where do the ward records live?" |
| `communications.py` | "Which channel publishes outward?" |
| `system.py` | "Is the backend still up?" |

The backend does not open a port for the browser. It only hears calls the gateway has already checked. When trying an API by hand, call `http://localhost:8000/api/opencity/...`. Do not call the container's private port.

How the five repositories split the work: [Read the system, simply](../guide/plain-language.md).
