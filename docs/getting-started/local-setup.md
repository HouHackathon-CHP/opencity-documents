<!--
  SPDX-FileCopyrightText: 2026 HouHackathon-CHP
  SPDX-License-Identifier: Apache-2.0
-->

# Khởi chạy Local Stack

Hướng dẫn dựng toàn bộ hệ sinh thái gồm **DX-OS Core**, **OpenCity Backend**, **OpenCity AI**, **OpenCity Frontend** và **OpenCity Mobile** trên máy cục bộ.

!!! tip "Nhanh nhất: dựng toàn bộ bằng 1 lệnh"
    Chỉ cần **git** và **Docker Compose 2.20+**. Script tải `dxos-core`, `opencity-backend`, `opencity-ai`, `opencity-frontend` cạnh nhau rồi dựng lõi, backend, AI và web tại <http://localhost:3000>.

    ```sh
    # Linux / macOS
    curl -fsSL https://raw.githubusercontent.com/HouHackathon-CHP/dxos-core/main/scripts/bootstrap.sh | sh
    ```

    ```powershell
    # Windows PowerShell
    irm https://raw.githubusercontent.com/HouHackathon-CHP/dxos-core/main/scripts/bootstrap.ps1 | iex
    ```

    Các mục dưới đây giải thích từng bước nếu bạn muốn tự ghép hoặc chạy riêng từng phần.

!!! abstract "Tóm tắt 6 bước (khoảng 15–25 phút, lần đầu cần tải image Docker)"
    1. Cài Docker, Python 3.10+, Node.js 20+ (và Android Studio nếu muốn chạy app) → mục 1.
    2. Tạo `dxos-core/.env` từ file mẫu → mục 2.
    3. `docker compose ... up --build -d`, rồi chạy 2 script khởi tạo → mục 3.
    4. **Kiểm tra stack đã sẵn sàng** bằng checklist → mục 3.1.
    5. `npm ci && npm run dev` cho Web Portal → mục 5.
    6. (Tùy chọn) `adb reverse` rồi Run app Android → mục 6.

---

## 1. Yêu cầu Hệ thống

| Thành phần | Phiên bản tối thiểu | Mục đích |
| --- | --- | --- |
| **Docker** | Docker Desktop / Docker Engine (Linux containers) | Chạy `dxos-core`, `opencity-backend`, `opencity-ai` |
| **Python** | `3.10+` (`3.12` khuyến nghị) | Chạy script khởi tạo (`smoke.py`, `smoke_app.py`) & test |
| **Node.js** | `20+` (kèm `npm`) | Build & chạy `opencity-frontend` |
| **Android Studio & JDK** | JDK `21`, Gradle `8.11.1` | Build & chạy `opencity-mobile` (tùy chọn) |

Đặt các repository ngang hàng trong cùng một thư mục gốc:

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

## 2. Cấu hình Biến môi trường Core

Tạo tệp `.env` từ tệp mẫu trong `dxos-core`:

=== "Windows (PowerShell)"

    ```powershell
    Copy-Item dxos-core\.env.example dxos-core\.env
    ```

=== "Linux / macOS (Bash)"

    ```bash
    cp dxos-core/.env.example dxos-core/.env
    ```

Mở `dxos-core/.env` và cập nhật các mật khẩu cục bộ. Để kích hoạt đồng bộ dữ liệu chất lượng không khí trực tiếp từ mạng lưới quan trắc quốc tế WAQI (`api.waqi.info`), điền thêm biến:

```env
WAQI_API_TOKEN=<your_waqi_token>
```

!!! note "Khi chưa có `WAQI_API_TOKEN`"
    Nếu để trống `WAQI_API_TOKEN`, hệ thống vẫn tự động khởi tạo đầy đủ **7 trạm Hà Nội mặc định** cho tenant `demo` với số liệu nền để giao diện và bản đồ hoạt động bình thường.

---

## 3. Khởi chạy Backend Stack (Docker Compose)

Chạy lệnh kết hợp `dxos-core/compose.yaml` và `opencity-backend/compose.stack.yaml` từ thư mục `opencity-backend`:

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

Kiểm tra trạng thái các container cho tới khi tất cả đạt `Up` / `healthy`:

```bash
docker compose --env-file ../dxos-core/.env -f ../dxos-core/compose.yaml -f compose.stack.yaml ps
```

Sau khi hệ thống sẵn sàng, chạy các script khởi tạo tài khoản và dữ liệu mẫu (các script này *idempotent*, có thể chạy lại nhiều lần an toàn):

```powershell
# 1. Tạo người dùng mẫu & cấu hình Keycloak tenant_id mapper + self-registration
python ..\dxos-core\scripts\smoke.py

# 2. Cấp phát 17 tài khoản cán bộ/công dân OpenCity và kiểm thử các API
python scripts\smoke_app.py

# 3. (Tùy chọn) Nạp 5 hồ sơ phản ánh SLA mẫu trên bản đồ Hà Nội
python scripts\seed_dashboard_demo.py
```

### 3.1. Kiểm tra stack đã sẵn sàng

Chạy `docker compose ... ps`. Ví dụ dưới đây là nhóm dịch vụ cơ bản; Compose hiện còn có `flowable` và `clamav` (và web nếu dùng full stack). Kiểm tra toàn bộ service bằng `docker compose ... config --services`; không dùng số lượng 8 làm điều kiện sẵn sàng:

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

Rồi thử 3 địa chỉ sau. Cột cuối là kết quả mong đợi:

| Bạn mở / chạy | Kết quả đúng | Nếu khác |
| --- | --- | --- |
| `curl http://localhost:8000/health` | `{"status":"ok","service":"gateway"}` | Gateway chưa chạy → xem `docker compose logs gateway` |
| `curl http://localhost:8081/realms/dxos/.well-known/openid-configuration` | JSON cấu hình OIDC, HTTP `200` | Keycloak chưa khởi động xong (mất 1–2 phút lần đầu), đợi rồi thử lại |
| Mở `http://localhost:8000/api/opencity/docs` trên trình duyệt | Trang Swagger như ảnh dưới | Xem mục *503 opencity is unavailable* ở phần xử lý sự cố |

<figure markdown>
  ![Swagger của OpenCity Domain API](../assets/screens/api-swagger.jpg)
  <figcaption>Trang Swagger của backend. Nút **Authorize** (góc phải) để dán access token khi muốn thử các API cần đăng nhập.</figcaption>
</figure>

!!! note "`401 Bearer token required` là bình thường"
    Gọi `GET /api/opencity/health` mà không có token sẽ trả `{"detail":"Bearer token required"}`. Đây là Gateway đang bảo vệ API đúng như thiết kế, **không phải lỗi**.

---

## 4. Khởi chạy Dịch vụ AI (`opencity-ai`) — Tùy chọn Độc lập

Khi chạy qua `compose.stack.yaml`, `opencity-ai` có thể được gắn vào mạng Docker nội bộ hoặc chạy độc lập để phát triển:

```bash
cd opencity-ai
python -m venv .venv
source .venv/bin/activate  # Hoặc .venv\Scripts\activate trên Windows
pip install -r requirements.txt -r requirements-dev.txt
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

---

## 5. Khởi chạy Web Portal (`opencity-frontend`)

```powershell
cd ..\opencity-frontend
Copy-Item .env.example .env.local
npm ci
npm run check:catalog
npm run check:licenses
npm run dev
```

Truy cập các địa chỉ cục bộ:
- **Web Portal:** `http://localhost:3000` (Bản production chính thức tại [https://opencity.id.vn/](https://opencity.id.vn/))
- **API Gateway & Swagger Docs:** `http://localhost:8000/api/opencity/docs`
- **Keycloak Admin Console:** `http://localhost:8081`

<figure markdown>
  ![Web Portal chạy local](../assets/screens/web-dashboard.jpg)
  <figcaption>Web Portal chạy ở `localhost:3000`. Nếu thấy màn hình này là frontend và backend đã nối đúng.</figcaption>
</figure>

Bấm **Đăng nhập** (góc phải trên) sẽ sang trang Keycloak. Nhập một trong các tài khoản ở [mục 7](#7-danh-sach-17-tai-khoan-kiem-thu-theo-vai-tro):

<figure markdown>
  ![Trang đăng nhập DX-OS](../assets/screens/keycloak-login.jpg)
  <figcaption>Trang đăng nhập DX-OS. Chưa có tài khoản thì bấm **Register**.</figcaption>
</figure>

!!! warning "Lưu ý Hostname đăng nhập OIDC"
    Luôn truy cập bằng `http://localhost:3000` (không dùng `127.0.0.1`) vì đây là origin hợp lệ đã đăng ký với Keycloak `dxos-web` và danh sách `CORS_ORIGINS` của Gateway.

---

## 6. Kết nối Android Emulator (`opencity-mobile`)

Để thiết bị hoặc Emulator Android gọi được Keycloak (`:8081`) và API Gateway (`:8000`) đang chạy trên máy host:

```powershell
$adb = "$env:LOCALAPPDATA\Android\Sdk\platform-tools\adb.exe"
& $adb reverse tcp:8081 tcp:8081
& $adb reverse tcp:8000 tcp:8000
```

Sau đó mở `opencity-mobile` trong Android Studio và bấm **Run** (hoặc build APK bằng dòng lệnh).

!!! danger "Gradle báo lỗi chỉ có đúng `25.0.2`"
    Gradle `8.11.1` của dự án **chưa chạy được trên JDK 25**. Nếu biến `JAVA_HOME` của máy trỏ tới JDK 25, `gradlew` dừng ngay với thông báo `What went wrong: 25.0.2`. Dùng JDK 21 cho lần chạy đó:

    ```powershell
    $env:JAVA_HOME = "C:\Users\<ban>\.jdks\jbr-21.0.11"   # hoặc JBR của Android Studio
    cd opencity-mobile
    .\gradlew.bat assembleDebug
    ```

    Trong Android Studio: **Settings → Build Tools → Gradle → Gradle JDK = 21**.

Mẹo khi dùng **Emulator** để thử định vị:

```powershell
# Cấp quyền vị trí cho app (khỏi bấm hộp thoại)
& $adb shell pm grant org.houhackathon.opencity android.permission.ACCESS_FINE_LOCATION
# Đặt vị trí giả (kinh độ trước, vĩ độ sau): đây là Cầu Giấy, Hà Nội
& $adb emu geo fix 105.7826 21.0368
```

Mở app, màn hình đầu tiên giống ảnh dưới là đã kết nối được Gateway (các con số **184**, **994**, **451**… lấy từ backend):

<div class="phone-grid" markdown>

<figure markdown>
  ![Ứng dụng Android đã kết nối](../assets/screens/app-home.jpg)
  <figcaption>App Android kết nối thành công.</figcaption>
</figure>

</div>

Các màn hình khác của app có trong [Hướng dẫn sử dụng](../guide/user-guide.md#phan-b-ung-dung-android).

---

## 7. Danh sách 17 Tài khoản Kiểm thử theo Vai trò

Mật khẩu tương ứng nằm trong `dxos-core/.env`:

| Tài khoản | Biến môi trường mật khẩu | Vai trò (`role`) | Phạm vi truy cập |
| --- | --- | --- | --- |
| `dxos-citizen` | `DEMO_CITIZEN_PASSWORD` | `citizen` | Gửi phản ánh, đặt lịch, khảo sát, TTHC & kiến nghị |
| `dxos-admin` | `DEMO_ADMIN_PASSWORD` | `admin` | Quản trị tổng thể `/admin` và toàn bộ phân hệ |
| `dxos-dispatcher` | `DEMO_DISPATCHER_PASSWORD` | `reports_dispatcher` | Điều phối viên tiếp nhận, phân công đơn vị & SLA Dashboard |
| `dxos-reports` | `DEMO_REPORTS_PASSWORD` | `reports_operator` | Cán bộ xử lý phản ánh khối hạ tầng (`unit_id=infrastructure`) |
| `dxos-reports-environment` | `DEMO_REPORTS_ENVIRONMENT_PASSWORD` | `reports_operator` | Cán bộ xử lý phản ánh khối môi trường (`unit_id=environment`) |
| `dxos-air-quality` | `DEMO_AIR_QUALITY_PASSWORD` | `air_quality_operator` | Quản lý trạm quan trắc, đồng bộ WAQI & phát cảnh báo |
| `dxos-digital-ward` | `DEMO_DIGITAL_WARD_PASSWORD` | `digital_ward_operator` | Quản lý hồ sơ xã/phường & bản đồ 126 đơn vị |
| `dxos-bus-search` | `DEMO_BUS_SEARCH_PASSWORD` | `bus_operator` | Quản lý tuyến xe buýt và điểm dừng |
| `dxos-bulletins` | `DEMO_BULLETINS_PASSWORD` | `bulletins_operator` | Đăng tin tức & cảnh báo khu vực |
| `dxos-surveys` | `DEMO_SURVEYS_PASSWORD` | `surveys_operator` | Tạo & tổng hợp khảo sát công dân |
| `dxos-appointments` | `DEMO_APPOINTMENTS_PASSWORD` | `appointments_operator` | Mở khung giờ & xử lý lịch hẹn tiếp công dân |
| `dxos-administrative-feedback` | `DEMO_ADMINISTRATIVE_FEEDBACK_PASSWORD` | `admin_feedback_operator` | Xử lý phản ánh thủ tục hành chính |
| `dxos-business-feedback` | `DEMO_BUSINESS_FEEDBACK_PASSWORD` | `business_feedback_operator` | Xử lý kiến nghị doanh nghiệp |
| `dxos-hotlines` | `DEMO_HOTLINES_PASSWORD` | `hotlines_operator` | Quản trị danh bạ đường dây nóng |
| `dxos-communications` | `DEMO_COMMUNICATIONS_PASSWORD` | `communications_operator` | Quản trị kênh truyền thông |
| `dxos-community` | `DEMO_COMMUNITY_PASSWORD` | `community_operator` | Quản trị nhóm cộng đồng |
| `dxos-social-feedback` | `DEMO_SOCIAL_FEEDBACK_PASSWORD` | `social_feedback_operator` | Quản trị phản ánh mạng xã hội |

---

## 8. Xử lý Sự cố Thường gặp (Troubleshooting)

??? question "Lỗi `401 Invalid access token` hoặc không chuyển hướng được về Keycloak"
    - Kiểm tra bạn đang truy cập đúng `http://localhost:3000` (không phải `127.0.0.1:3000`).
    - Đảm bảo container `identity` (Keycloak) đã ở trạng thái `healthy` trước khi đăng nhập.
    - Chạy lại `python ..\dxos-core\scripts\smoke.py` để đồng bộ mapper `tenant_id` và cấu hình client `dxos-web`.

??? question "Lỗi `503 opencity is unavailable` từ API Gateway"
    - Kiểm tra container `opencity-backend` đã chạy thành công và không lỗi import khi khởi động:
      `docker compose logs -f opencity-backend`
    - Xác nhận biến `EXTRA_UPSTREAMS` trong Gateway trỏ đúng tới `http://opencity-backend:8000`.

??? question "Bản đồ 126 xã/phường hoặc xe buýt trống dữ liệu"
    - Đảm bảo các tệp `data/wards_boundaries.geojson` và `data/bus_osm.geojson` tồn tại trong `opencity-backend` và container có quyền đọc.
    - Khi gọi `GET /api/opencity/wards` hoặc `GET /api/opencity/bus/stops` lần đầu, backend sẽ tự động nạp dữ liệu vào SQLite.

??? question "Trang web hiện vòng xoay "Đang tải dữ liệu đô thị…" mãi không vào"
    - Lần đầu mở bằng `npm run dev`, Vite phải biên dịch nhiều module nên có thể mất 20–40 giây. Đợi thêm hoặc dùng `npm run build && npm run preview`.
    - Mở DevTools (F12) → tab *Network*. Nếu thấy các request tới `localhost:8000` hoặc `localhost:8081` đỏ, kiểm tra lại mục 3.1.

??? question "Keycloak báo `Invalid parameter: redirect_uri`"
    - Bạn đang mở web ở địa chỉ khác `http://localhost:3000` (ví dụ cổng 4173 của `vite preview`, hay `127.0.0.1`). Client `dxos-web` chỉ chấp nhận các redirect đã đăng ký.
    - Chạy lại `python ..\dxos-core\scripts\smoke.py`, hoặc thêm địa chỉ mới vào *Valid redirect URIs* của client `dxos-web` trong Keycloak Admin (`http://localhost:8081`).

??? question "App Android báo không kết nối được hoặc đăng nhập quay vòng"
    - Chạy lại `adb reverse tcp:8081 tcp:8081` và `adb reverse tcp:8000 tcp:8000`. Mỗi lần khởi động lại emulator phải chạy lại hai lệnh này.
    - Kiểm tra `GATEWAY_URL` và `IDENTITY_URL` trong `local.properties` (xem [Ứng dụng Android](../modules/mobile-app.md)).

??? question "Bản đồ không phóng vào vị trí của tôi / ô vị trí báo lỗi"
    - Trình duyệt chỉ cho định vị trên `https://` hoặc `localhost`. Hãy cho phép quyền vị trí khi trình duyệt hỏi.
    - Trên máy tính để bàn không có GPS, trình duyệt định vị bằng wifi nên có thể lệch vài chục đến vài trăm mét; thử trên điện thoại để có độ chính xác cao.
    - Muốn thử không cần ra ngoài: Chrome DevTools → *More tools → Sensors → Location* để đặt vị trí giả.

??? question "Gradle: `What went wrong: 25.0.2`"
    Xem hộp cảnh báo ở mục 6: dùng JDK 21 thay vì JDK 25 cho `JAVA_HOME`.

??? question "Cổng 3000, 8000 hoặc 8081 đang bị chiếm"
    - Windows: `netstat -ano | findstr :3000` rồi `taskkill /PID <pid> /F`.
    - Linux/macOS: `lsof -i :3000` rồi `kill <pid>`.

## Stack kiểm thử BPMN và apps

Từ thư mục `dxos-core`, với backend/frontend đặt cạnh nhau và cùng có code tích hợp runtime:

```powershell
docker compose --env-file .env.example -p dxos-pnp-test -f compose.yaml -f compose.pnp-test.yaml -f compose.integration-test.yaml up --build -d
python scripts/smoke_full_stack.py
```

Web: `http://localhost:18300/apps`; Gateway: `18000`; Keycloak: `18081`. Smoke cấp tài khoản demo và tạo dữ liệu thử. Overlay này tắt AI. Dùng nhất quán `localhost` cho OIDC. Xem [tích hợp ứng dụng](../architecture/application-integration.md) để cài gói.
