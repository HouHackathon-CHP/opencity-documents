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
1. Mở thư mục `opencity-mobile` trong **Android Studio** (đảm bảo dùng **JDK 21**).
2. Bấm **Run** (hoặc chạy lệnh `./gradlew.bat :app:installDebug`).
3. Đăng nhập bằng tài khoản công dân mẫu `dxos-citizen` (mật khẩu `DEMO_CITIZEN_PASSWORD` trong `dxos-core/.env`).

---

## 4. Cấu hình Biến thể Build (`debug` vs `release`)

Mặc định bản `debug` kết nối tới `http://localhost:8081` và `http://127.0.0.1:8000`. Có thể ghi đè endpoint qua file `local.properties` (không commit):

```properties
OPENCITY_GATEWAY_URL=http://10.0.2.2:8000
OPENCITY_ISSUER_URL=http://10.0.2.2:8081/realms/dxos
```

!!! warning "Lưu ý cho bản phát hành (`release`)"
    Bản `release` chặn hoàn toàn HTTP cleartext; trước khi phát hành chính thức cần cấu hình domain HTTPS công khai và redirect URI OIDC tương ứng trên Keycloak.
