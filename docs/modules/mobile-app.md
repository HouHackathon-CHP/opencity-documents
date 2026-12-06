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

# Ứng dụng Android (`opencity-mobile`)

`opencity-mobile` là ứng dụng di động bản địa (Layer 3) viết bằng **Kotlin** và **Jetpack Compose**, giúp người dân tương tác trực tiếp với nền tảng OpenCity mọi lúc mọi nơi.

---

## 1. Kiến trúc & Công nghệ

| Thành phần | Công nghệ | Vai trò |
| --- | --- | --- |
| **Ngôn ngữ & UI** | `Kotlin` + `Jetpack Compose` (Material 3) | Giao diện hiện đại, phản hồi mượt mà |
| **Xác thực SSO** | `AppAuth` (OIDC + PKCE `S256`) | Đăng nhập & đăng ký công dân (`prompt=create`) qua custom scheme `opencity://auth` |
| **Bảo mật Token** | `Android Keystore` | Mã hóa an toàn access token & refresh token trên thiết bị, tự động làm mới token |
| **Bản đồ** | `MapLibre Native` | Hiển thị bản đồ tương tác, chọn tọa độ GPS khi gửi phản ánh và xem tin cảnh báo |
| **Build System** | `Gradle 8.11.1` (JDK 21) | Quản lý phụ thuộc và build APK/AAB |

---

## 2. Chức năng Chính

1. **Đăng nhập & Đăng ký Công dân**: Xác thực trực tiếp với Keycloak (`dxos-mobile`), không lưu mật khẩu trên ứng dụng.
2. **Gửi Phản ánh Hiện trường**:
   - Đính kèm ảnh chụp thực tế từ camera/thư viện và tọa độ GPS trên bản đồ.
   - Hỗ trợ lưu **bản nháp cục bộ (Draft)** khi chưa có mạng hoặc chưa hoàn tất nội dung.
3. **Theo dõi Tiến độ & Thông báo**: Xem trạng thái xử lý từng phản ánh và nhận thông báo trong hộp thư `/notifications`.
4. **Tiện ích Công dân**:
   - Xem tin tức & cảnh báo có tọa độ trên bản đồ.
   - Tham gia khảo sát cộng đồng, đặt lịch tiếp công dân và gửi phản ánh thủ tục hành chính.
   - Tra cứu danh bạ **đường dây nóng** và chạm để mở trình quay số của điện thoại.

---

## 3. Cài đặt & Kết nối Local Emulator

### Bước 1: Mở cổng kết nối `adb reverse`
Trên máy tính đang chạy `dxos-core` và `opencity-backend`, chuyển tiếp cổng để Android Emulator gọi được `localhost:8081` (Keycloak) và `localhost:8000` (Gateway):

```powershell
$adb = "$env:LOCALAPPDATA\Android\Sdk\platform-tools\adb.exe"
& $adb reverse tcp:8081 tcp:8081
& $adb reverse tcp:8000 tcp:8000
```

### Bước 2: Build & Chạy ứng dụng
1. Cài **Android Studio** kèm **JDK 21** (Temurin 21 hoặc JBR 21). Trong Android Studio: **Settings → Build Tools → Gradle → Gradle JDK = 21**.
2. Mở thư mục `opencity-mobile`. Android Studio tự tạo `local.properties` với `sdk.dir` của máy bạn. File này **không commit**.
3. **Không** ghi `org.gradle.java.home=C:\\Users\\...` vào `gradle.properties` của repo. Nếu máy bạn cần chỉ JDK riêng, ghi vào `%USERPROFILE%\.gradle\gradle.properties` (Windows) hoặc `~/.gradle/gradle.properties` (macOS/Linux).
4. Bấm **Run**, hoặc chạy:
   ```powershell
   .\gradlew.bat :app:installDebug
   ```
   APK tự build nằm ở `app/build/outputs/apk/debug/app-debug.apk`.
5. Đăng nhập thử bằng `dxos-citizen` (mật khẩu `DEMO_CITIZEN_PASSWORD` trong `dxos-core/.env`).

Người khác tải repo về **không cần** `gradle.properties` của bạn. Repo chỉ giữ cấu hình chung (`android.useAndroidX`, bộ nhớ Gradle). Mỗi máy tự chọn JDK 21 và SDK của mình.

---

## 4. Cấu hình Biến thể Build (`debug` vs `release`)

Mặc định bản `debug` kết nối tới `http://localhost:8081` (Keycloak) và `http://127.0.0.1:8000` (Gateway). Ghi đè trong `local.properties` (không commit). Tên biến đúng với `app/build.gradle.kts`:

```properties
# Máy local + emulator
GATEWAY_URL=http://127.0.0.1:8000
IDENTITY_URL=http://localhost:8081

# Hoặc server đang chạy (HTTPS)
# GATEWAY_URL=https://opencity.id.vn
# IDENTITY_URL=https://opencity.id.vn/kc
```

App tự ghép `/api/opencity/...` và `/realms/dxos/...`. Không dán nguyên URL đăng nhập của web (`client_id=dxos-web&redirect_uri=...`) vào đây. Client app là `dxos-mobile`, redirect `opencity://auth`.

!!! warning "Lưu ý cho bản phát hành (`release`)"
    Bản `release` chặn hoàn toàn HTTP cleartext; trước khi phát hành chính thức cần cấu hình domain HTTPS công khai và redirect URI OIDC tương ứng trên Keycloak.

## 5. Điện thoại làm gì khi người dân cầm máy

Năm mục dưới cùng của app: **Khám phá**, **Phản ánh**, **Tin tức**, **Bản đồ**, **Tài khoản**.

| Mục | Người dân làm gì | File chính |
| --- | --- | --- |
| Khám phá | Mở không khí, xe buýt, đỗ xe, du lịch, trường, bệnh viện, xã/phường, lịch hẹn, khảo sát, nhóm, đường dây nóng | `AirQualityScreen`, `BusNetworkScreen`, `ParkingScreen`, `TourismScreen`, `EducationScreen`, `HealthcareScreen`, `DigitalWardScreen`, `AppointmentsScreen`, `CommunityGroupsScreen`, `HotlinesScreen` |
| Phản ánh | Viết, chụp, nói, hoặc lưu nháp khi mất mạng | `NewReportScreen`, `SocialFeedbackScreen`, `AdministrativeFeedbackScreen`, `BusinessFeedbackScreen` |
| Tin tức | Đọc bản tin và hộp thư | `NotificationsScreen` và màn tin |
| Bản đồ | Gõ điểm đi và điểm đến, chọn gợi ý ngay dưới ô đang gõ, hoặc ghim rồi kéo bản đồ. Có đường thì camera căn vào đoạn nối hai điểm. Nhà được đùn 3D khi zoom gần | `MapScreen`, `GreenRouteScreen` |
| Tài khoản | Đăng nhập Keycloak, xem quyền của mình | màn tài khoản trong `Screens.kt` |

Hai ô điểm đi và điểm đến thuộc bản đồ đang phát triển trên nhánh tính năng chỉ đường. Nhánh `dev` có thể chưa gộp phần này. Khi đã gộp, hành vi trên là hành vi người dùng thấy.

App không tự quyết đội nào xử lý phản ánh. Nó gửi chữ, ảnh và tọa độ. Backend và AI mới đưa ra gợi ý, cán bộ mới giao việc.

[Đọc hệ thống dễ hiểu](../guide/plain-language.md) kể nốt đoạn đường sau khi app đã gửi.

## 6. Ảnh chụp màn hình

Chụp trên Emulator **Pixel 6a**, dữ liệu từ stack local. Hướng dẫn từng màn hình có ở [Hướng dẫn sử dụng](../guide/user-guide.md#phan-b-ung-dung-android).

<div class="phone-grid" markdown>

<figure markdown>
  ![Khám phá](../assets/screens/app-home.jpg)
  <figcaption>Khám phá</figcaption>
</figure>

<figure markdown>
  ![Bản đồ](../assets/screens/app-map.jpg)
  <figcaption>Bản đồ</figcaption>
</figure>

<figure markdown>
  ![Xe buýt](../assets/screens/app-bus-pick.jpg)
  <figcaption>Tìm đường xe buýt</figcaption>
</figure>

</div>

<div class="phone-grid" markdown>

<figure markdown>
  ![Y tế](../assets/screens/app-healthcare.jpg)
  <figcaption>Y tế & Cấp cứu</figcaption>
</figure>

<figure markdown>
  ![Chi tiết](../assets/screens/app-facility-detail.jpg)
  <figcaption>Chi tiết cơ sở</figcaption>
</figure>

<figure markdown>
  ![Lộ trình](../assets/screens/app-route.jpg)
  <figcaption>Lộ trình</figcaption>
</figure>

</div>

### Hành vi của bản đồ chỉ đường

- Thứ tự chế độ trong thẻ chỉ đường là **Xe buýt**, **Đi bộ**, **Xe cộ**; mặc định là xe buýt.
- Sau khi chọn đích, camera **phóng vào điểm xuất phát** (vị trí của bạn) thay vì thu nhỏ cả tuyến; dùng nút `+`/`−` hoặc cử chỉ để thu phóng.
- Khi đang xem lộ trình xe buýt, các nút phóng to, thu nhỏ, định vị và tải lại vẫn hiện, nằm ngay trên thẻ lộ trình.

!!! warning "Lỗi build `25.0.2`"
    Gradle 8.11.1 chưa chạy trên JDK 25. Đặt `JAVA_HOME` về JDK 21 (xem [Khởi chạy Local Stack](../getting-started/local-setup.md#6-ket-noi-android-emulator-opencity-mobile)).
