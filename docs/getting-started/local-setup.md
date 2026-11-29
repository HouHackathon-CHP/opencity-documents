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

# Khởi chạy Local Stack

Hướng dẫn dựng toàn bộ hệ sinh thái gồm **DX-OS Core**, **OpenCity Backend**, **OpenCity AI**, **OpenCity Frontend** và **OpenCity Mobile** trên máy cục bộ.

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

Sau đó mở `opencity-mobile` trong Android Studio và bấm **Run** (hoặc `./gradlew.bat :app:installDebug`).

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
