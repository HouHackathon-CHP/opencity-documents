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

# Android App (`opencity-mobile`)

`opencity-mobile` is the native Android application (Layer 3) built with **Kotlin** and **Jetpack Compose**, enabling citizens to interact with OpenCity anytime, anywhere.

---

## 1. Architecture & Tech Stack

| Component | Technology | Role |
| --- | --- | --- |
| **Language & UI** | `Kotlin` + `Jetpack Compose` (Material 3) | Modern, responsive native UI |
| **SSO Auth** | `AppAuth` (OIDC + PKCE `S256`) | Sign-in & citizen self-registration (`prompt=create`) via custom scheme `opencity://auth` |
| **Token Security** | `Android Keystore` | Hardware-backed encryption for access & refresh tokens with automatic refresh |
| **Maps** | `MapLibre Native` | Interactive map rendering, GPS pin selection for reports, and geo-tagged alerts |
| **Build System** | `Gradle 8.11.1` (JDK 21) | Dependency management and APK/AAB builds |

---

## 2. Core Features

1. **Citizen Sign-In & Registration**: Authenticates directly with Keycloak (`dxos-mobile`) without storing passwords on the device.
2. **Field Report Submission**:
   - Attach camera/gallery photos and pinpoint GPS coordinates on the map.
   - Supports **local offline drafts (Draft)** when offline or before submission.
3. **Progress Tracking & Inbox**: Track resolution status for each report and receive notifications in `/notifications`.
4. **Civic Utilities**:
   - View geo-tagged bulletins and area alerts on the map.
   - Participate in community surveys, book citizen appointments, and submit administrative feedback.
   - Browse the **hotline directory** with one-tap dialing.

---

## 3. Local Emulator Setup

### Step 1: Forward Ports via `adb reverse`
On the host running `dxos-core` and `opencity-backend`, forward ports so the Android Emulator can reach `localhost:8081` (Keycloak) and `localhost:8000` (Gateway):

```powershell
$adb = "$env:LOCALAPPDATA\Android\Sdk\platform-tools\adb.exe"
& $adb reverse tcp:8081 tcp:8081
& $adb reverse tcp:8000 tcp:8000
```

### Step 2: Build & Run
1. Install **Android Studio** with **JDK 21** (Temurin 21 or JBR 21). In Android Studio: **Settings → Build Tools → Gradle → Gradle JDK = 21**.
2. Open the `opencity-mobile` folder. Android Studio creates `local.properties` with your machine's `sdk.dir`. That file is **not committed**.
3. Do **not** put `org.gradle.java.home=C:\\Users\\...` in the repo `gradle.properties`. If your machine needs a private JDK path, put it in `%USERPROFILE%\.gradle\gradle.properties` (Windows) or `~/.gradle/gradle.properties` (macOS/Linux).
4. Click **Run**, or run:
   ```powershell
   .\gradlew.bat :app:installDebug
   ```
   The APK lands at `app/build/outputs/apk/debug/app-debug.apk`.
5. Sign in with `dxos-citizen` (password `DEMO_CITIZEN_PASSWORD` in `dxos-core/.env`).

Other people cloning the repo do **not** need your `gradle.properties`. The repo only keeps shared settings (`android.useAndroidX`, Gradle memory). Each machine picks its own JDK 21 and SDK.

---

## 4. Build Variants (`debug` vs `release`)

By default, `debug` builds connect to `http://localhost:8081` (Keycloak) and `http://127.0.0.1:8000` (Gateway). Override them in `local.properties` (untracked). Names must match `app/build.gradle.kts`:

```properties
# Local machine + emulator
GATEWAY_URL=http://127.0.0.1:8000
IDENTITY_URL=http://localhost:8081

# Or the live server (HTTPS)
# GATEWAY_URL=https://opencity.id.vn
# IDENTITY_URL=https://opencity.id.vn/kc
```

The app appends `/api/opencity/...` and `/realms/dxos/...` itself. Do not paste the full web login URL (`client_id=dxos-web&redirect_uri=...`) here. The app client is `dxos-mobile` with redirect `opencity://auth`.

!!! warning "Note for `release` builds"
    `release` builds strictly block cleartext HTTP traffic; configure a public HTTPS domain and matching OIDC redirect URIs in Keycloak before production release.

## 5. What the phone does in someone's hand

The five items along the bottom: **Explore**, **Reports**, **News**, **Map**, **Account**.

| Item | What the person does | Main file |
| --- | --- | --- |
| Explore | Open air, buses, parking, tourism, schools, clinics, wards, appointments, surveys, groups, hotlines | `AirQualityScreen`, `BusNetworkScreen`, `ParkingScreen`, `TourismScreen`, `EducationScreen`, `HealthcareScreen`, `DigitalWardScreen`, `AppointmentsScreen`, `CommunityGroupsScreen`, `HotlinesScreen` |
| Reports | Write, photograph, speak, or keep a draft when the network drops | `NewReportScreen`, `SocialFeedbackScreen`, `AdministrativeFeedbackScreen`, `BusinessFeedbackScreen` |
| News | Read bulletins and the inbox | `NotificationsScreen` and the news screen |
| Map | Type an origin and a destination, pick a suggestion under the field you are typing in, or drop a pin and drag the map. Once a route exists, the camera frames the line between the two points. Buildings extrude in 3D when you zoom in | `MapScreen`, `GreenRouteScreen` |
| Account | Sign in with Keycloak and see your own roles | the account screen in `Screens.kt` |

The two origin and destination fields belong to the map work on the directions feature branch. `dev` may not include that part yet. After it is merged, the behavior above is what a person sees.

The app does not decide which unit handles a report. It sends text, a photo, and coordinates. The backend and the AI suggest, and an officer assigns.

[Read the system, simply](../guide/plain-language.md) continues the path after the app has sent the request.

## 6. Screenshots

Captured on a **Pixel 6a** emulator against the local stack. Per-screen walkthrough: [illustrated user guide](../guide/user-guide.md#part-b-android-app).

<div class="phone-grid" markdown>

<figure markdown>
  ![Explore](../../assets/screens/app-home.jpg)
  <figcaption>Explore</figcaption>
</figure>

<figure markdown>
  ![Map](../../assets/screens/app-map.jpg)
  <figcaption>Map</figcaption>
</figure>

<figure markdown>
  ![Bus](../../assets/screens/app-bus-pick.jpg)
  <figcaption>Bus trip planner</figcaption>
</figure>

</div>

<div class="phone-grid" markdown>

<figure markdown>
  ![Healthcare](../../assets/screens/app-healthcare.jpg)
  <figcaption>Healthcare & emergency</figcaption>
</figure>

<figure markdown>
  ![Detail](../../assets/screens/app-facility-detail.jpg)
  <figcaption>Facility detail</figcaption>
</figure>

<figure markdown>
  ![Route](../../assets/screens/app-route.jpg)
  <figcaption>Route</figcaption>
</figure>

</div>

### Map directions behaviour

- Mode order in the directions card is **Bus**, **Walk**, **Drive**; the default is bus.
- After you pick a destination, the camera **zooms to the start point** (your position) instead of fitting the whole route; use `+`/`−` or gestures to zoom out.
- While a bus journey is shown, the zoom, locate and refresh buttons stay visible just above the journey card.

!!! warning "Build error `25.0.2`"
    Gradle 8.11.1 cannot run on JDK 25. Set `JAVA_HOME` to JDK 21 (see [Local Stack Setup](../getting-started/local-setup.md)).
