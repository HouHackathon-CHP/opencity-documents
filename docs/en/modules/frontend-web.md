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

# OpenCity Web Portal (`opencity-frontend`)

`opencity-frontend` is the Layer 3 Web UI for both **Citizens** and **Operations Officers**, live in production at **[https://opencity.id.vn/](https://opencity.id.vn/)**.

---

## 1. Core Stack

| Technology | Version | Role |
| --- | --- | --- |
| **React** | `19` | Primary UI library |
| **TypeScript** | `5.7` | End-to-end type safety for API contracts & GIS layers |
| **Vite** | `6.0` | Bundler and dev server (`localhost:3000`) |
| **MapLibre GL JS** | `6.16` | 2D & 3D vector/raster map rendering (pitch/tilt, 3D building extrusions) |
| **oidc-client-ts** | Latest | OIDC Authorization Code + PKCE (`S256`) authentication with Keycloak `dxos-web` |

---

## 2. 60-Service Catalog & Interactive Maps

### Service Catalog (`services/catalog.json`)
- Contains **60 civic service concepts** organized into **12 smart-city groups**.
- Supports accent-insensitive Vietnamese search, category filtering, and local favorites (`localStorage`).
- **23 services are connected end-to-end** with `opencity-backend` and `dxos-core`.

### 2D / 3D Map System (MapLibre GL JS)

| Page / Route | Core Functionality |
| --- | --- |
| **Air Quality (`/air-quality`)** | Displays live VN-AQI across 7 Hanoi stations, 24-hour history charts, QCVN health advisories, and WAQI sync controls for officers |
| **126 Wards Map (`/ward-map`)** | 2D/3D view toggle, ward boundary highlighting, district/ward search, office/population metadata, and inline editing for admins |
| **Bus Finder (`/bus-search`)** | Searches 184 routes and 5,052 stops, renders bus corridors & walk-routing paths |
| **Parking (`/parking`)** | Displays capacity, fee structure, 24/7 status, security, and OpenStreetMap directions |
| **Reports Map (`/reports/map`)** | Visualizes field report hotspots filtered by status & urgency |
| **Tourism, Heritage, Health & Education** | Interactive lookup maps at `/tourism`, `/heritage`, `/healthcare`, `/education` |

---

## 3. Officer Governance UI & RBAC

- On sign-in, the Web Portal calls `GET /api/opencity/me/capabilities` to retrieve the user's real roles and `unit_id` from Gateway/Backend.
- The navigation menu dynamically shows or hides governance routes (`/admin`, `/reports/dashboard`, `/digital-wards`, etc.) based on permissions (with API Gateway and Backend remaining the authoritative security boundary).
- **SLA Dashboard (`/reports/dashboard`)**: Real-time report resolution tracker highlighting cases due within 24h and overdue.

---

## 4. Verification & Build Commands

```bash
cd opencity-frontend
npm ci
npm run check:catalog    # Validate services/catalog.json integrity
npm run check:licenses   # Audit all npm package licenses
npm run build            # TypeScript check & production bundle (dist/)
```

## 5. Read each screen by the job it does

Each file in `src/pages/` is one counter. A resident never needs the file name. The person changing the code does.

| The person wants to | Open | Sign-in? |
| --- | --- | --- |
| Find one of 60 services | `CatalogPage` | No. Favorites stay on the device |
| See air, buses, parking, wards, tourism, schools, clinics | `AirQualityPage`, `BusSearchPage`, `ParkingPage`, `WardMapPage`, `TourismPage`, `EducationPage`, `HealthcarePage` | No |
| Read news or call a hotline | `BulletinsPage`, `HotlinesPage` | No |
| Send a report, including from the map | `ReportsPage`, `ReportsMapPage` | Yes |
| Book a meeting, answer a survey, comment on a procedure or a business issue | `AppointmentsPage`, `SurveysPage`, `AdministrativeFeedbackPage`, `BusinessFeedbackPage` | Yes |
| Open mail, groups, or community comments | `NotificationsPage`, `CommunityGroupsPage`, `SocialFeedbackPage` | Yes |
| Watch deadlines | `ReportsDashboardPage` | Dispatcher or admin |
| Edit ward data, administer, or publish | `DigitalWardPage`, `AdminPage`, `CommunicationsPage` | The matching officer role |

The menu hides an item when the role is missing. That is only to keep the screen calm. Typing the URL directly is still refused by the gateway and the backend.

The full path, from tapping send to an officer receiving the case, is in [Read the system, simply](../guide/plain-language.md).

## 6. Screenshots

A step-by-step walkthrough is in the [illustrated user guide](../guide/user-guide.md).

| Route | Screen |
| --- | --- |
| `/` | Urban Center dashboard |
| `/bus-search` | Bus route lookup, trip planner, stops |
| `/healthcare`, `/education`, `/tourism`, `/parking` | Lookups with in-map directions |
| `/air-quality` | VN-AQI air quality |
| `/ward-map` | 126-ward map |

<figure markdown>
  ![Urban Center dashboard](../../assets/screens/web-dashboard.jpg)
  <figcaption>Route `/`: Urban Center dashboard.</figcaption>
</figure>

<figure markdown>
  ![Bus trip result](../../assets/screens/web-bus-result.jpg)
  <figcaption>Route `/bus-search?tab=find`: trip result; the walking leg is a dashed line that follows streets.</figcaption>
</figure>

<figure markdown>
  ![In-page directions](../../assets/screens/web-directions.jpg)
  <figcaption>Walking directions on the map of the healthcare page (`DirectionsPanel`).</figcaption>
</figure>

### In-page directions (`DirectionsPanel`)

`src/components/DirectionsPanel.tsx` is shared by the healthcare, education, tourism, parking and bus pages:

- Three buttons: **Bus** (first, emphasised), **Walk**, **Drive**. Bus opens `/bus-search?tab=find&to_lat=…&to_lng=…&to_name=…`.
- Walking and driving routes come from `routing.openstreetmap.de` (`routed-foot`, `routed-car`); if the service fails, a straight line is drawn and labelled as an estimate.
- While you move, `watchUser()` follows your position. If you stray more than **45 m** from the route on 2 consecutive fixes (accuracy better than 80 m, at least 8 s since the last reroute), the route is recomputed from your current position.
- The heading arrow uses GPS heading while moving or the device compass when still. Desktops without a compass show a faint arrow for the camera direction.
- The `useLiveUser` hook (`src/lib/useLiveUser.ts`) shows the position dot and zooms to the user on the first fix on map pages.
