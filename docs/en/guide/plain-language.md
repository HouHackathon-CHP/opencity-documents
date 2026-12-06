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

# Read the system, simply

<div class="oc-tldr" markdown="1">
<div class="oc-tldr-title">Read this page first</div>

OpenCity is not one app. It is **five repositories** doing five jobs and talking through one gateway. This page follows what a person is trying to do, then attaches the technical name. To boot the stack, see [Local Stack Setup](../getting-started/local-setup.md).
</div>

## 1. Five repositories, five jobs

Think of a city office with five rooms. Each room is a repository. No room does another room's work.

| Repository | Picture it as | What it actually does | Does a person open it? |
| --- | --- | --- | --- |
| [`dxos-core`](../core/dxos-core.md) | Front desk and filing room | Sign-in, token checks, records, photos, status history | No. It only opens two doors: sign-in `:8081` and the API `:8000` |
| [`opencity-backend`](../modules/backend-api.md) | City services desk | Reports, air, buses, parking, wards, appointments, hotlines | Not directly. Every call goes through `:8000/api/opencity/...` |
| [`opencity-ai`](../modules/ai-service.md) | A reader and a listener for Vietnamese | Classify a report, guess urgency, find duplicates, turn speech into text | No. Only the backend calls it |
| [`opencity-frontend`](../modules/frontend-web.md) | The browser counter | Screens for residents and officers, 2D/3D maps | Yes. [opencity.id.vn](https://opencity.id.vn/) or `localhost:3000` |
| [`opencity-mobile`](../modules/mobile-app.md) | The phone counter | The same jobs as the web, plus offline drafts and a handheld map | Yes. The Android app |

The three layers in the architecture page are just short names:

- **Layer 3** is what people touch: web and Android.
- **Layer 1** is reusable for another city: sign-in, gateway, storage, workflow.
- **Layer 2** is OpenCity-specific: reports, the Hanoi map, Vietnamese AI.

A portal for another province would keep layer 1 and rewrite the domain parts of layers 2 and 3.

## 2. One report, end to end

Someone sees a leaning power pole, opens the app or the site, takes a photo, and taps send. This is the order behind that tap:

1. **The app asks who you are.**  
   The browser or Android opens Keycloak (`dxos-core`, port `8081`). The person signs in. Keycloak returns a JWT. The app does not keep the password.

2. **The app uses one door.**  
   Photo, text, and coordinates go to `http://…:8000/api/opencity/reports`. There is no shortcut into the database.

3. **The gateway reads the token.**  
   It checks the `RS256` signature. If it is valid, it adds: who you are (`X-DXOS-User`), which locality (`X-DXOS-Tenant`), which unit if you are an officer (`X-DXOS-Unit`), and which roles (`X-DXOS-Roles`). Then it forwards the call to the backend and strips the `/api/opencity` prefix.

4. **The backend stores the case and asks the AI.**  
   The photo goes to SeaweedFS. The record goes to the Data Service. Workflow `report-handling` starts at `submitted`. `opencity-ai` reads the sentence: which unit, how urgent, and whether a nearby report already says the same thing.

5. **An officer sees their own work.**  
   A dispatcher sees every case in the locality and assigns a unit (`unit_id`) plus a deadline (`due_at`). Only that unit's operator sees the case. When it is finished, the status becomes `resolved`. Every change is stored: who, when, and the note.

For the diagram, see [Three-layer architecture](../architecture/overview.md). For who may do what, see [OIDC and RBAC](../architecture/auth-rbac.md).

## 3. What needs a sign-in?

A resident can **look** without an account:

- news and alerts (`/bulletins`)
- hotlines (`/hotlines`)
- air quality (`/air-quality/...`)
- buses (`/bus/...`)
- parking (`/parking`)
- ward boundaries (`/wards`)
- tourism (`/tourism`)
- schools, clinics, and facilities (`/facilities`)

Anything that **writes** needs a sign-in: reports, appointments, surveys, my notifications, administrative feedback, business feedback.

Opening the map does not need an account. Tapping "Send" does.

## 4. What `dxos-core` is holding

It runs with Docker Compose. Five jobs, kept apart from OpenCity's own rules:

| Compose name | Plain name | Port |
| --- | --- | --- |
| `identity` | Keycloak account book, realm `dxos` | On your machine: `8081` |
| `gateway` | The only API door | On your machine: `8000` |
| `data` | JSON filing cabinet per locality, with an edit log | Docker network only |
| `object-store` | SeaweedFS photo store, bucket `dxos-objects` | Docker network only, S3 port `8333` |
| `workflow` | Status book. A report follows `report-handling.json` | Docker network only |

Report status, in everyday words:

`just sent` → `assigned to a unit` → `in progress` → `done`  
There is a side path, "please move this to another unit". If the dispatcher agrees, the case moves and the old unit loses access.

The gateway finds the backend through `EXTRA_UPSTREAMS`: the key `opencity` points at `http://opencity-backend:8000`. So `GET /api/opencity/wards` becomes `GET /wards` inside the backend.

Ports, public routes, and how to attach another service: [DX-OS Core](../core/dxos-core.md).

## 5. What `opencity-backend` does that people notice

Each job is a file in `app/api/routes/`. Open that file when you need the exact request and response.

| The person is trying to | Route file | Easy note |
| --- | --- | --- |
| Send and follow a report | `reports.py` | Photos up to 10 MB, JPEG/PNG/WebP. AI hints and an SLA board |
| Read news and alerts | `bulletins.py` | Public to read. Publishing needs a role |
| Call a hotline | `hotlines.py` | A directory. The app only opens the phone dialer |
| Check the air | `air_quality.py` | Public numbers. Only an officer can sync WAQI |
| Find a bus, walk to a stop | `bus_search.py` | OSM routes and stops |
| Find parking | `parking.py` | Lots near a point |
| See wards on a map | `ward.py` | Boundary GeoJSON |
| Schools, clinics, facilities | `facilities.py` | Filter by facility type |
| Tourism spots | `tourism.py` | OSM points |
| Book a meeting | `appointments.py` | Sign-in required |
| Complain about a procedure | `administrative_feedback.py` | Sign-in required |
| A business petition | `business_feedback.py` | Sign-in required |
| Answer a survey | `surveys.py` | Sign-in required to respond |
| Join a community group | `community.py` | Membership and posts |
| Comment on a public topic | `social_feedback.py` | Opinions by topic |
| Open the inbox | `notifications.py` | Only the signed-in person's mail |
| Open admin | `admin.py` | `admin` only |

Swagger while the stack is up: `http://localhost:8000/api/opencity/docs`.

The backend does **not** check the JWT itself. It trusts the `X-DXOS-*` headers and only accepts a call that carries the same `X-Internal-Secret` as the gateway. A direct call into the backend container is rejected.

## 6. `opencity-ai` answers two questions

There is no screen. The backend asks, the AI returns JSON.

**Read a report** (E5, one model, three answers: unit, attention level, duplicates):

- Which unit? Infrastructure, environment, transport, or general intake.
- How urgent? High, normal, or low.
- Is there an older nearby report with the same meaning? With a similarity score.

**Hear a sentence** (Vietnamese PhoWhisper): audio in, Vietnamese text out. The app uses that text to prefill the report title and body.

Example: "The power pole in front of my house is leaning and a wire is touching the ground."  
The model should lean toward infrastructure and high urgency, because it sounds unsafe. A person still presses assign. The AI only suggests.

Models and licenses: [AI service](../modules/ai-service.md).

## 7. Which screens the web has

`opencity-frontend` is React. Each screen is a file in `src/pages/`.

**A resident can open these immediately**

- `CatalogPage` — 60 services, 12 groups, diacritic-insensitive search, favorites stored on the device
- `AirQualityPage`, `BusSearchPage`, `ParkingPage`, `WardMapPage`, `TourismPage`, `EducationPage`, `HealthcarePage`
- `BulletinsPage`, `HotlinesPage`

**Sign-in required**

- `ReportsPage` and `ReportsMapPage` — send and follow reports
- `AppointmentsPage`, `SurveysPage`, `AdministrativeFeedbackPage`, `BusinessFeedbackPage`
- `NotificationsPage`, `CommunityGroupsPage`, `SocialFeedbackPage`

**Officers only. The menu hides the item when the role is missing**

- `ReportsDashboardPage` — SLA, cases due within 24 hours, and overdue cases
- `DigitalWardPage` — ward records
- `AdminPage` — administration
- `CommunicationsPage` — communication channels

After sign-in, Keycloak returns to `AuthCallback`. The menu reads `/me/capabilities` to decide what to show. Hiding a menu item is only to reduce clutter. The real lock is the gateway and the backend.

## 8. Where the Android app differs

Same layer 3, same API door, same PKCE sign-in. Tokens sit in the Android Keystore.

What the phone does more clearly:

- **One map screen** (`MapScreen`): origin, destination, suggestions under the field you are typing in, a pin to drag the map and pick a place, 3D buildings, and a camera that frames the line between the two points once a route exists.
- **A walking choice** (`GreenRouteScreen`): compare a cleaner-air route with the shortest route.
- **No network while writing a report**: the draft stays on the phone and sends later.
- **Speak instead of type**: the microphone sends audio to the AI and the text lands back in the form.
- **Hotlines**: tapping a number opens the phone dialer.

The other screens match the web: air, buses, parking, tourism, schools, clinics, wards, appointments, surveys, groups, notifications.

A debug build reaches your computer through `adb reverse` to `127.0.0.1:8000` and `localhost:8081`. Do not commit `local.properties`.

## 9. Which repository to open

| You want to change | Open |
| --- | --- |
| Button copy, web screen order | `opencity-frontend` |
| App copy, the phone map | `opencity-mobile` |
| A missing API field, SLA rules, map data | `opencity-backend` |
| A wrong classification, bad speech-to-text | `opencity-ai` |
| Sign-in, CORS, a public route, case status | `dxos-core` |
| The page you are reading | `opencity-documents` |

A finished feature usually touches two repositories: the backend changes the API, and the web or the app changes the screen. Do not put business rules in the app. The app displays and sends the request.

## 10. Questions that come up

**The site loads, but sending a report returns 401.**  
Looking at the map is a public GET. Sending a report needs a JWT. Sign in, and open the site as `http://localhost:3000`, not `127.0.0.1`, because Keycloak only lists the `localhost` origin.

**An officer cannot see a case that was just given to another unit.**  
That is the design. `reports_operator` only sees cases whose `unit_id` is their own.

**Has the AI already assigned the case?**  
No. The AI writes a suggestion. The dispatcher presses assign, and only then does the workflow change status.

**Did this page skip an endpoint?**  
The full list you can try is Swagger: `http://localhost:8000/api/opencity/docs` while the stack is running. This page is the path and the place to edit, not a copy of every field.
