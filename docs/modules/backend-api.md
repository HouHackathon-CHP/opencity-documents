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
<div class="oc-tldr-title">Hiểu nhanh trong 30 giây</div>
`opencity-backend` là **trung tâm xử lý nghiệp vụ** của OpenCity. Nó nhận request đã được Gateway kiểm tra, sau đó điều phối dữ liệu giữa **lõi DX-OS**, **AI tiếng Việt**, **dữ liệu bản đồ mở (GeoJSON)** và **trạm quan trắc quốc tế WAQI**.

- Tài liệu thử nghiệm API trực tiếp (khi đang chạy local):
  - **Swagger UI:** `http://localhost:8000/api/opencity/docs`
  - **ReDoc:** `http://localhost:8000/api/opencity/redoc`
</div>

---

## 1. Cấu trúc Mã nguồn 4 Lớp

```text
opencity-backend/
├── app/
│   ├── api/routes/       # Tiếp nhận HTTP request & kiểm tra quyền đầu vào
│   ├── schemas/          # Định nghĩa khuôn mẫu dữ liệu (Pydantic v2)
│   ├── services/         # Logic nghiệp vụ: SLA, đồng bộ WAQI, tìm đường xe buýt
│   ├── repositories/     # Giao tiếp SQLite & gọi DX-OS Core Data/Workflow
│   └── main.py           # Khởi tạo FastAPI & nạp dữ liệu nền khi khởi động
├── data/
│   ├── wards_boundaries.geojson  # Ranh giới 126 xã/phường Hà Nội
│   ├── bus_osm.geojson           # 184 tuyến & 5.052 điểm dừng xe buýt OSM
│   └── tourism_osm.geojson       # Dữ liệu điểm du lịch & di tích
├── scripts/              # Cấp phát 17 tài khoản, smoke test & seed dữ liệu mẫu
└── tests/                # Bộ kiểm thử pytest
```

---

## 2. Chi tiết Các Phân hệ Nghiệp vụ

=== "Phản ánh Hiện trường & SLA"

    1. **Công dân gửi phản ánh**: Tải lên tối đa `10 MB` ảnh (kiểm tra định dạng JPEG/PNG/WebP) kèm tọa độ GPS. Ảnh được đẩy sang SeaweedFS S3, bản ghi lưu vào `data` service và khởi tạo quy trình `report-handling`.
    2. **Gợi ý phân luồng AI**: Endpoint `/reports/{id}/triage-suggestion` kết hợp `insight` và `opencity-ai` để xếp hạng đơn vị (`infrastructure`, `environment`, `transport`, `intake`) và cảnh báo trùng lặp.
    3. **Điều phối & Kiểm soát `unit_id`**:
       - `reports_dispatcher` phân công đơn vị xử lý và đặt hạn `due_at`.
       - `reports_operator` chỉ thấy hồ sơ thuộc `unit_id` của mình; thực hiện `/accept` (tiếp nhận), `/progress` (cập nhật tiến độ), `/transfer-request` (xin chuyển đơn vị) hoặc `/actions/resolve` (hoàn thành).
    4. **SLA Dashboard (`/reports/dashboard`)**: Thống kê thời gian thực hồ sơ mới, đang làm, sắp đến hạn trong 24h và quá hạn.

=== "Quan trắc Không khí (WAQI)"

    - **7 Trạm mặc định Hà Nội**: Tự động tạo `HN-CAUGIAY`, `HN-HADONG`, `HN-HOANKIEM`, `HN-KIMLIEN`, `HN-LONGBIEN`, `HN-MYDINH`, `HN-TAYHO` cho tenant `demo` (tự bù trạm nếu thiếu).
    - **Đồng bộ Trực tiếp từ `api.waqi.info`**:
      - Gửi tọa độ GPS của từng trạm tới WAQI để lấy chỉ số thật: VN-AQI, PM<sub>2.5</sub>, PM<sub>10</sub>, nhiệt độ, độ ẩm, CO, NO<sub>2</sub>, O<sub>3</sub>, SO<sub>2</sub>.
      - Giữ nguyên `null` nếu trạm thiếu chỉ số (không tự bịa số liệu). Tự động làm mới mỗi 15 phút hoặc đồng bộ ngay qua `POST /air-quality/sync`.
    - **Quản trị & Cảnh báo**: Cán bộ môi trường có thể thêm trạm mới, chuyển trạng thái (`active`, `maintenance`, `hidden`) và phát cảnh báo ô nhiễm diện rộng.

=== "126 Xã/Phường & Giao thông OSM"

    - **126 Xã/Phường Hà Nội (`/wards`)**: Tự động nạp ranh giới GeoJSON và siêu dữ liệu (diện tích, dân số ước tính, trụ sở, đường dây nóng) từ `data/wards_boundaries.geojson` vào `wards.sqlite3`.
    - **Xe buýt & Tìm đường đi bộ (`/bus/*`)**: Nạp **184 tuyến và 5.052 điểm dừng** từ `data/bus_osm.geojson`, tìm tuyến trực tiếp / chuyển tuyến (`/bus/find`), tính lộ trình đi bộ (`/bus/walk-route`) và ước tính lượng CO<sub>2</sub> tiết kiệm.
    - **Bãi đỗ xe, Du lịch & Cơ sở công cộng**: Tra cứu sức chứa, phí gửi xe, trạng thái 24/7, điểm du lịch, di tích, bệnh viện, nhà thuốc và trường học.

=== "Hành chính Công & Cộng đồng"

    - **Thông báo (`/notifications`)**: Hộp thư cá nhân; tự động sinh nhắc nhở sắp đến hạn / quá hạn SLA không trùng lặp.
    - **Đường dây nóng (`/hotlines`) & Tin tức (`/bulletins`)**: Danh bạ hỗ trợ và bản tin cảnh báo gắn tọa độ.
    - **Khảo sát (`/surveys`) & Đặt lịch (`/appointments`)**: Khảo sát 1 lựa chọn/tài khoản và đặt lịch tiếp công dân theo khung giờ còn trống.
    - **Phản ánh TTHC & Kiến nghị Doanh nghiệp**: Trao đổi hai chiều có lưu lịch sử xử lý đầy đủ.
    - **Truyền thông, Cộng đồng & Quản trị**: `/communications`, `/community/groups`, `/social-feedback`, `/digital-ward` và `/admin/overview`.

---

## 3. Bảng Tra cứu Nhanh Các API Chính (Tiền tố `/api/opencity`)

| Nhóm | Phương thức & Đường dẫn | Quyền yêu cầu | Mô tả |
| --- | --- | --- | --- |
| **Hệ thống** | <span class="oc-method oc-get">GET</span> `/health` | Công khai | Kiểm tra trạng thái backend |
| **Phân quyền** | <span class="oc-method oc-get">GET</span> `/me/capabilities` | Đã đăng nhập | Lấy danh sách vai trò, `unit_id` và quyền menu của user |
| **Phản ánh** | <span class="oc-method oc-get">GET</span> <span class="oc-method oc-post">POST</span> `/reports` | Đã đăng nhập | Xem danh sách hoặc tạo phản ánh mới kèm ảnh & GPS |
| **Điều phối** | <span class="oc-method oc-post">POST</span> `/reports/{id}/assign` | `reports_dispatcher` / `admin` | Gán `unit_id` và hạn xử lý `due_at` |
| **Xử lý** | <span class="oc-method oc-post">POST</span> `/reports/{id}/accept`, `/progress`, `/actions/resolve` | `reports_operator` | Cập nhật tiến độ xử lý theo đúng `unit_id` |
| **SLA** | <span class="oc-method oc-get">GET</span> `/reports/dashboard` | `reports_dispatcher` / `admin` | Thống kê SLA & tải công việc từng đơn vị |
| **Không khí** | <span class="oc-method oc-get">GET</span> `/air-quality/summary`, `/stations` | Công khai | Chỉ số AQI và dữ liệu các trạm quan trắc |
| **Đồng bộ AQI** | <span class="oc-method oc-post">POST</span> `/air-quality/sync` | `air_quality_operator` / `admin` | Kéo số liệu mới nhất từ mạng lưới WAQI |
| **Xã/Phường** | <span class="oc-method oc-get">GET</span> `/wards`, `/wards/{id}` | Công khai | Danh sách & GeoJSON ranh giới 126 xã/phường |
| **Xe buýt** | <span class="oc-method oc-get">GET</span> `/bus/routes`, `/bus/stops`, `/bus/find`, `/bus/walk-route` | Công khai | Tra cứu tuyến buýt & tìm lộ trình tối ưu |
| **Hành chính** | <span class="oc-method oc-get">GET</span> <span class="oc-method oc-post">POST</span> `/appointments`, `/administrative-feedback`, `/business-feedback` | Đã đăng nhập | Đặt lịch hẹn & gửi phản ánh TTHC / doanh nghiệp |

## 4. Đọc API theo file, không theo trí nhớ

Mỗi dòng trên là một việc. Mỗi việc nằm trong một file `app/api/routes/`. Khi Swagger và trang này lệch nhau, **tin file và Swagger đang chạy**, rồi sửa trang này.

| File | Câu người dùng đang hỏi |
| --- | --- |
| `reports.py` | "Tôi vừa gửi, ai nhận, đến hạn chưa?" |
| `bulletins.py` | "Hôm nay phường báo gì?" |
| `hotlines.py` | "Gọi ai?" |
| `air_quality.py` | "Không khí chỗ này thế nào?" |
| `bus_search.py` | "Đi buýt nào, đi bộ bao xa tới trạm?" |
| `parking.py` | "Đỗ gần đây được không?" |
| `ward.py` | "Tôi đang đứng ở xã/phường nào?" |
| `facilities.py` | "Trường và bệnh viện gần đây?" |
| `tourism.py` | "Gần đây có điểm nào đáng ghé?" |
| `appointments.py` | "Tôi đặt được lịch gặp cán bộ không?" |
| `administrative_feedback.py` | "Thủ tục này làm khó quá." |
| `business_feedback.py` | "Doanh nghiệp tôi cần kiến nghị." |
| `surveys.py` | "Phiếu hỏi này trả lời thế nào?" |
| `community.py` | "Nhóm tổ dân phố đăng gì?" |
| `social_feedback.py` | "Mọi người đang bàn việc gì?" |
| `notifications.py` | "Có thư mới cho tôi không?" |
| `admin.py` | "Tôi là quản trị, tôi sửa được gì?" |
| `digital_ward.py` | "Hồ sơ xã/phường nằm ở đâu?" |
| `communications.py` | "Kênh thông báo ra ngoài là gì?" |
| `system.py` | "Backend còn sống không?" |

Backend không mở cổng cho trình duyệt. Nó chỉ nghe lời Gateway đã kiểm tra thẻ. Vì vậy khi thử API bằng tay, hãy gọi `http://localhost:8000/api/opencity/...`, đừng gọi thẳng cổng nội bộ của container.

Cách năm kho mã chia việc: [Đọc hệ thống dễ hiểu](../guide/plain-language.md).
