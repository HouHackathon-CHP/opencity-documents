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

# Illustrated User Guide

A walkthrough of the real **Web Portal** and **Android app** screens, in the order a resident would use them. Screenshots come from the local stack ([Local Stack Setup](../getting-started/local-setup.md)) loaded with Hanoi open data.

!!! tip "No sign-in needed to look things up"
    Maps, buses, parking, air quality, healthcare, schools, tourism and the 126 wards are **public**. You only sign in to **submit reports**, book appointments, take surveys, or use officer features.

## Part A. Web Portal

Open **`http://localhost:3000`** (production: [opencity.id.vn](https://opencity.id.vn/)).

### A1. Urban Center

Four KPI cards (air quality, buses and parking, wards, tourism), a live 3D map and a summary list. The filter chips above the map toggle data layers; the moon button switches light/dark.

<figure markdown>
  ![Urban Center](../../assets/screens/web-dashboard.jpg)
  <figcaption>Urban Center dashboard.</figcaption>
</figure>

<figure markdown>
  ![Dark theme](../../assets/screens/web-dashboard-dark.jpg)
  <figcaption>Dark theme.</figcaption>
</figure>

On a phone the same page switches to one column and the sidebar collapses into a menu button.

<div class="phone-grid" markdown>

<figure markdown>
  ![Web on a phone](../../assets/screens/web-mobile-dashboard.jpg)
  <figcaption>Web Portal in a phone browser</figcaption>
</figure>

</div>

### A2. Bus lookup and trip planner

**Giao thông đô thị → Tra cứu Xe buýt OSM** has four tabs: route lookup, trip planner, stops, network overview.

<figure markdown>
  ![Bus route lookup](../../assets/screens/web-bus-routes.jpg)
  <figcaption>184 routes, each drawable on the 3D map.</figcaption>
</figure>

In the planner, allow location access: the start point fills with **your position** and the **nearest stop**, and the map zooms to you (blue dot with a heading arrow). Enter a destination or tap a quick suggestion, then **Tìm tuyến xe buýt nhanh nhất**.

<figure markdown>
  ![Trip planner](../../assets/screens/web-bus-find.jpg)
  <figcaption>Enter a destination or pick a suggestion.</figcaption>
</figure>

<figure markdown>
  ![Trip result](../../assets/screens/web-bus-result.jpg)
  <figcaption>Result: route 34, 64 m walk to the boarding stop, then 14 stops.</figcaption>
</figure>

<figure markdown>
  ![Stops](../../assets/screens/web-bus-stops.jpg)
  <figcaption>5,052 stops, each listing the routes through it.</figcaption>
</figure>

### A3. Directions to hospitals, schools, sights, parking

On the **Healthcare**, **Education**, **Tourism** and **Parking** pages, click a place. A card appears on the map with three buttons: **Xe buýt** (bus, first), **Đi bộ** (walk) and **Xe cộ** (drive). It shows distance and estimated time; if you stray about 45 m off the route, it reroutes from where you are.

<figure markdown>
  ![Directions](../../assets/screens/web-directions.jpg)
  <figcaption>Walking directions: 625 m, about 8 minutes.</figcaption>
</figure>

<figure markdown>
  ![Healthcare](../../assets/screens/web-healthcare.jpg)
  <figcaption>Healthcare: 451 facilities.</figcaption>
</figure>

<figure markdown>
  ![Education](../../assets/screens/web-education.jpg)
  <figcaption>Education: 1,678 schools.</figcaption>
</figure>

<figure markdown>
  ![Tourism](../../assets/screens/web-tourism.jpg)
  <figcaption>Tourism: 387 sights.</figcaption>
</figure>

<figure markdown>
  ![Parking](../../assets/screens/web-parking.jpg)
  <figcaption>Parking: 994 lots.</figcaption>
</figure>

### A4. Air quality and wards

<figure markdown>
  ![Air quality](../../assets/screens/web-air-quality.jpg)
  <figcaption>VN-AQI stations and health advice.</figcaption>
</figure>

<figure markdown>
  ![Ward map](../../assets/screens/web-ward-map.jpg)
  <figcaption>126 wards with boundaries, area, population and hotline.</figcaption>
</figure>

### A5. Sign in

**Đăng nhập** redirects to DX-OS (Keycloak). Use **Sign In**, or **Register** to create a citizen account (role `citizen` is assigned automatically).

<figure markdown>
  ![DX-OS sign-in](../../assets/screens/keycloak-login.jpg)
  <figcaption>Shared sign-in page for web and Android.</figcaption>
</figure>

## Part B. Android app

Captured on a Pixel 6a emulator. Setup: [Android app](../modules/mobile-app.md).

<div class="phone-grid" markdown>

<figure markdown>
  ![Explore](../../assets/screens/app-home.jpg)
  <figcaption>Explore: 12 services</figcaption>
</figure>

<figure markdown>
  ![Reports](../../assets/screens/app-reports.jpg)
  <figcaption>Reports: sign-in prompt</figcaption>
</figure>

<figure markdown>
  ![News](../../assets/screens/app-news.jpg)
  <figcaption>News and alerts</figcaption>
</figure>

</div>

<div class="phone-grid" markdown>

<figure markdown>
  ![Map](../../assets/screens/app-map.jpg)
  <figcaption>Map with from/to fields</figcaption>
</figure>

<figure markdown>
  ![Account](../../assets/screens/app-account.jpg)
  <figcaption>Account</figcaption>
</figure>

<figure markdown>
  ![Bus network](../../assets/screens/app-bus.jpg)
  <figcaption>Bus network</figcaption>
</figure>

</div>

<div class="phone-grid" markdown>

<figure markdown>
  ![Bus trip](../../assets/screens/app-bus-pick.jpg)
  <figcaption>Bus trip planner</figcaption>
</figure>

<figure markdown>
  ![Healthcare](../../assets/screens/app-healthcare.jpg)
  <figcaption>Healthcare list</figcaption>
</figure>

<figure markdown>
  ![Route](../../assets/screens/app-route.jpg)
  <figcaption>Route</figcaption>
</figure>

</div>

## Part C. For admins and developers

| Interface | Local address | Use |
| --- | --- | --- |
| **Web Portal** | `http://localhost:3000` | End-user UI |
| **Swagger** | `http://localhost:8000/api/opencity/docs` | Try APIs; **Authorize** takes an access token |
| **Keycloak** | `http://localhost:8081` | Users, roles, clients |

<figure markdown>
  ![Swagger](../../assets/screens/api-swagger.jpg)
  <figcaption>Swagger for the OpenCity Domain API.</figcaption>
</figure>
