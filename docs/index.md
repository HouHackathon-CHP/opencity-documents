---
template: home.html
hide:
  - navigation
  - toc
---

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

<div class="oc-stats" markdown="0">
  <div class="oc-stat-card">
    <div class="oc-stat-value">5 Repos</div>
    <div class="oc-stat-label">Tách biệt rõ ràng: Core, Backend, AI, Web &amp; Android</div>
  </div>
  <div class="oc-stat-card">
    <div class="oc-stat-value">23 / 60</div>
    <div class="oc-stat-label">Dịch vụ công dân đã vận hành hoàn chỉnh end-to-end</div>
  </div>
  <div class="oc-stat-card">
    <div class="oc-stat-value">126</div>
    <div class="oc-stat-label">Ranh giới xã/phường Hà Nội hiển thị bản đồ 2D/3D</div>
  </div>
  <div class="oc-stat-card">
    <div class="oc-stat-value">17 Roles</div>
    <div class="oc-stat-label">Vai trò phân quyền tự động từ công dân đến admin</div>
  </div>
</div>

## Bạn muốn tìm gì hôm nay?

<div class="grid cards" markdown>

-   :material-rocket-launch:{ .lg .middle } **Tôi mới tìm hiểu dự án**

    ---

    Xem cách 3 tầng hệ thống phối hợp qua một ví dụ thực tế ngay bên dưới, sau đó dựng toàn bộ hệ thống trên máy theo từng bước có ảnh minh họa (khoảng 15–25 phút lần đầu).

    [:octicons-arrow-right-24: Khởi chạy Local Stack](getting-started/local-setup.md) · [Hướng dẫn sử dụng](guide/user-guide.md)

-   :material-shield-lock:{ .lg .middle } **Tôi làm Backend / Kiến trúc / Bảo mật**

    ---

    Tìm hiểu cách API Gateway xác thực JWT, tiêm header `X-DXOS-*`, phân tách `tenant_id`, quản lý `unit_id` và danh sách endpoint REST.

    [:octicons-arrow-right-24: Kiến trúc & Bảo mật](architecture/overview.md) · [Backend API](modules/backend-api.md)

-   :material-brain:{ .lg .middle } **Tôi làm AI / NLP Tiếng Việt**

    ---

    Khám phá mô hình **Multilingual E5** phân loại phản ánh, đánh giá mức cần chú ý, phát hiện trùng lặp GPS và nhận dạng giọng nói **PhoWhisper**.

    [:octicons-arrow-right-24: Dịch vụ AI Tiếng Việt](modules/ai-service.md)

-   :material-monitor-cellphone:{ .lg .middle } **Tôi làm Web / Mobile / Vận hành**

    ---

    Xem cấu trúc React 19 + MapLibre 2D/3D, Android Kotlin + AppAuth PKCE, quy trình test tự động, CI/CD và cách đóng góp mã nguồn.

    [:octicons-arrow-right-24: Web Portal](modules/frontend-web.md) · [Mobile App](modules/mobile-app.md)

</div>

---

## 1. Hiểu nhanh Hệ thống qua 1 Ví dụ Thực tế

Thay vì đọc ngay các khái niệm trừu tượng, hãy hình dung **một người dân thấy cột điện nghiêng ngoài đường và mở ứng dụng OpenCity để báo cáo**:

<div class="oc-steps" markdown="0">
  <div class="oc-step">
    <div class="oc-step-num">1</div>
    <h4>Gửi phản ánh (Lớp 3)</h4>
    <p>Người dân chụp ảnh, chọn vị trí GPS trên Web hoặc Android (có thể đọc bằng giọng nói) và bấm Gửi.</p>
  </div>
  <div class="oc-step">
    <div class="oc-step-num">2</div>
    <h4>Kiểm tra vé vào cửa (Lớp 1)</h4>
    <p><strong>API Gateway</strong> kiểm tra thẻ đăng nhập (JWT từ Keycloak), xác định đúng người dùng, địa phương và chuyển vào trong.</p>
  </div>
  <div class="oc-step">
    <div class="oc-step-num">3</div>
    <h4>AI đọc hiểu &amp; gợi ý (Lớp 2)</h4>
    <p><strong>OpenCity AI</strong> đọc câu mô tả, nhận ra đây là việc khẩn cấp của khối <em>Hạ tầng &amp; Chiếu sáng</em> và kiểm tra xem gần đó đã có ai báo chưa.</p>
  </div>
  <div class="oc-step">
    <div class="oc-step-num">4</div>
    <h4>Lưu trữ &amp; Điều phối (Lớp 1 &amp; 2)</h4>
    <p>Ảnh lưu vào kho S3, hồ sơ lưu vào PostgreSQL, hệ thống gửi thông báo cho Điều phối viên để giao cho đúng đơn vị xử lý.</p>
  </div>
</div>

### Tại sao lại phải tách thành 3 tầng thay vì viết chung 1 chỗ?

<div class="oc-spotlight">
  <div markdown="1">

Nếu viết tất cả vào một ứng dụng duy nhất, mỗi khi muốn làm thêm app cho **một tỉnh/thành phố khác** hoặc **một lĩnh vực mới** (y tế, giáo dục...), đội ngũ lại phải viết lại từ đầu phần đăng nhập, phân quyền, lưu ảnh và theo dõi tiến độ.

Bằng cách tách thành **3 tầng**:

- **Lớp 1 (`dxos-core`)** là "bộ khung nhà" dùng chung: lo đăng nhập, bảo mật, lưu dữ liệu, lưu ảnh và quy trình trạng thái.
- **Lớp 2 (`opencity-backend` & `opencity-ai`)** là "phòng nghiệp vụ & AI": lo xử lý phản ánh, đo AQI, bản đồ 126 xã/phường, tìm xe buýt và phân tích tiếng Việt.
- **Lớp 3 (`opencity-frontend` & `opencity-mobile`)** là "mặt tiền" cho người dân và cán bộ sử dụng trên trình duyệt và điện thoại.

  </div>
  <div class="oc-spotlight-media">
    <img src="assets/images/feature-architecture.jpg" alt="Kiến trúc 3 tầng OpenCity & DX-OS">
  </div>
</div>

---

## 2. Sơ đồ Kết nối Toàn hệ thống

```mermaid
flowchart LR
    subgraph L3["Lớp 3 · Giao diện Người dùng"]
        WEB["opencity-frontend\nWeb 2D/3D (React 19)"]
        MOB["opencity-mobile\nAndroid App (Kotlin)"]
    end

    subgraph L1E["Lớp 1 · Cửa ngõ Bảo mật (dxos-core)"]
        KC["Keycloak 26.4\nĐăng nhập SSO"]
        GW["API Gateway\nKiểm tra JWT & Định tuyến"]
    end

    subgraph L2["Lớp 2 · Nghiệp vụ & AI"]
        API["opencity-backend\nXử lý Nghiệp vụ Đô thị"]
        AI["opencity-ai\nE5 + PhoWhisper + VieNeu TTS"]
    end

    subgraph L1C["Lớp 1 · Lưu trữ & Quy trình (dxos-core)"]
        DATA["Data Service\nPostgreSQL + SeaweedFS S3"]
        WF["Workflow Engine\nQuản lý Trạng thái"]
    end

    WEB & MOB -->|1. Đăng nhập| KC
    WEB & MOB -->|2. Gọi API| GW
    GW -->|3. Xác thực| KC
    GW -->|4. Chuyển tiếp| API
    API -->|5. Phân tích AI| AI
    API -->|6. Lưu trữ & Trạng thái| DATA & WF
```

---

## 3. Hệ sinh thái 5 Repository

<div class="grid cards" markdown>

-   :material-server-network:{ .lg .middle } **01 · `dxos-core` — Hạ tầng Lõi (Lớp 1)**

    ---

    Cung cấp 5 dịch vụ nền tảng chạy bằng Docker: Đăng nhập SSO (`Keycloak`), Cổng bảo mật (`Gateway`), Kho dữ liệu & ảnh (`PostgreSQL` + `SeaweedFS`), Máy trạng thái (`Workflow`) và Phân loại nhanh (`Insight`).

    [:octicons-arrow-right-24: Xem chi tiết DX-OS Core](core/dxos-core.md) · [GitHub](https://github.com/HouHackathon-CHP/dxos-core)

-   :material-api:{ .lg .middle } **02 · `opencity-backend` — API Nghiệp vụ (Lớp 2)**

    ---

    Trái tim xử lý của OpenCity: điều phối phản ánh SLA, đồng bộ chỉ số không khí WAQI, bản đồ 126 xã/phường, tìm tuyến xe buýt OSM, bãi đỗ xe, đặt lịch và phản ánh TTHC.

    [:octicons-arrow-right-24: Xem chi tiết Backend API](modules/backend-api.md) · [GitHub](https://github.com/HouHackathon-CHP/opencity-backend)

-   :material-head-cog:{ .lg .middle } **03 · `opencity-ai` — Trí tuệ Nhân tạo (Lớp 2)**

    ---

    Chạy mô hình **Multilingual E5** (phân loại đơn vị, đánh giá mức cần chú ý, phát hiện trùng lặp theo vị trí GPS) và **PhoWhisper** chuyển giọng nói tiếng Việt thành văn bản.

    [:octicons-arrow-right-24: Xem chi tiết Dịch vụ AI](modules/ai-service.md) · [GitHub](https://github.com/HouHackathon-CHP/opencity-ai)

-   :material-web:{ .lg .middle } **04 · `opencity-frontend` — Cổng Web (Lớp 3)**

    ---

    Giao diện Web cho công dân và cán bộ: danh mục 60 dịch vụ, bản đồ 2D/3D (không khí, 126 xã/phường, xe buýt, bãi đỗ xe) và bảng điều phối SLA theo thời gian thực.

    [:octicons-arrow-right-24: Xem chi tiết Web Portal](modules/frontend-web.md) · [GitHub](https://github.com/HouHackathon-CHP/opencity-frontend)

-   :material-cellphone:{ .lg .middle } **05 · `opencity-mobile` — Ứng dụng Android (Lớp 3)**

    ---

    Ứng dụng Kotlin + Jetpack Compose cho phép công dân gửi phản ánh kèm ảnh & GPS, lưu bản nháp offline, nhận thông báo, khảo sát, đặt lịch và gọi đường dây nóng.

    [:octicons-arrow-right-24: Xem chi tiết Mobile App](modules/mobile-app.md) · [GitHub](https://github.com/HouHackathon-CHP/opencity-mobile)

</div>

---

## 4. Khám phá Chi tiết theo Tính năng

=== "Phản ánh Hiện trường & SLA"

    - **Công dân gửi dễ dàng**: Chụp ảnh (tối đa 10 MB), chọn điểm trên bản đồ và gửi phản ánh.
    - **AI tự động gợi ý**: Dựa vào nội dung mô tả, hệ thống gợi ý sẵn đơn vị phụ trách (`Hạ tầng`, `Môi trường`, `Giao thông`, `Tiếp nhận chung`) và mức độ khẩn cấp.
    - **Bảo mật theo đơn vị (`unit_id`)**: Chỉ đơn vị được Điều phối viên giao việc mới nhìn thấy hồ sơ; khi chuyển sang đơn vị khác, đơn vị cũ tự động mất quyền xem.
    - **Theo dõi hạn xử lý (SLA)**: Bảng thống kê đếm số việc mới, đang làm, sắp đến hạn trong 24 giờ và quá hạn để nhắc nhở tự động.

=== "Quan trắc Không khí (WAQI)"

    - **7 Trạm Hà Nội mặc định**: Cầu Giấy, Hà Đông, Hoàn Kiếm, Kim Liên, Long Biên, Mỹ Đình, Tây Hồ.
    - **Số liệu thật từ trạm quốc tế**: Tự động đồng bộ mỗi 15 phút từ `api.waqi.info` các chỉ số VN-AQI, bụi mịn PM<sub>2.5</sub>, PM<sub>10</sub>, nhiệt độ, độ ẩm, khí thải. Nếu trạm thiếu chỉ số nào, hệ thống giữ nguyên trạng thái trung thực chứ không tự bịa số.
    - **Cảnh báo người dân**: Cán bộ môi trường có thể bật/tắt bảo trì trạm và phát cảnh báo ô nhiễm diện rộng.

=== "Bản đồ 126 Xã/Phường & Đô thị"

    - **126 Xã/Phường Hà Nội**: Hiển thị ranh giới 2D/3D kèm diện tích, dân số ước tính, địa chỉ trụ sở và đường dây nóng.
    - **Xe buýt & Đi bộ**: Dữ liệu từ OpenStreetMap gồm **184 tuyến và 5.052 điểm dừng**, hỗ trợ tìm đường chuyển tuyến và ước tính lượng CO<sub>2</sub> tiết kiệm.
    - **Bãi đỗ xe, Du lịch, Y tế & Giáo dục**: Tra cứu nhanh sức chứa bãi đỗ xe, di tích lịch sử, bệnh viện, nhà thuốc và trường học.

=== "Hành chính Công & Cộng đồng"

    - **Đường dây nóng**: Danh bạ hỗ trợ nhanh (trên Android chạm là mở trình quay số).
    - **Tin tức, Khảo sát & Đặt lịch**: Nhận thông báo khu vực, tham gia khảo sát 1 lượt/tài khoản, đặt lịch hẹn tiếp công dân theo khung giờ còn trống.
    - **Phản ánh TTHC & Kiến nghị Doanh nghiệp**: Trao đổi hai chiều có lưu toàn bộ lịch sử trả lời và yêu cầu bổ sung hồ sơ.
