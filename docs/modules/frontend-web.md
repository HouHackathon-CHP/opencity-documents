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

# Cổng Web OpenCity (`opencity-frontend`)

`opencity-frontend` là giao diện Web (Layer 3) dành cho cả **Công dân** và **Cán bộ Điều hành**, truy cập bản chính thức tại **[https://opencity.id.vn/](https://opencity.id.vn/)**.

---

## 1. Công nghệ Cốt lõi

| Công nghệ | Phiên bản | Vai trò |
| --- | --- | --- |
| **React** | `19` | Thư viện UI chính |
| **TypeScript** | `5.7` | An toàn kiểu dữ liệu cho toàn bộ API contracts & bản đồ |
| **Vite** | `6.0` | Bundler và dev server (`localhost:3000`) |
| **MapLibre GL JS** | `6.16` | Render bản đồ vector/raster 2D & 3D (nghiêng góc nhìn, đùn khối công trình) |
| **oidc-client-ts** | Latest | Xác thực OIDC Authorization Code + PKCE (`S256`) với Keycloak `dxos-web` |

---

## 2. Danh mục 60 Dịch vụ & Bản đồ Tương tác

### Danh mục Dịch vụ (`services/catalog.json`)
- Gồm **60 khái niệm dịch vụ** chia thành **12 nhóm** đô thị thông minh.
- Hỗ trợ tìm kiếm tiếng Việt không dấu, lọc theo nhóm, lưu dịch vụ yêu thích cục bộ (`localStorage`).
- **23 dịch vụ đã kết nối end-to-end** với `opencity-backend` và `dxos-core`.

### Hệ thống Bản đồ 2D / 3D (MapLibre GL JS)

| Trang / Route | Chức năng chính |
| --- | --- |
| **Chất lượng Không khí (`/air-quality`)** | Hiển thị trực tiếp chỉ số VN-AQI tại 7 khu vực Hà Nội, biểu đồ lịch sử 24 giờ, khuyến nghị sức khỏe theo QCVN và nút đồng bộ WAQI cho cán bộ |
| **Bản đồ 126 Xã/Phường (`/ward-map`)** | Chuyển đổi góc nhìn 2D/3D, tô màu phân vùng khi chọn, tìm nhanh theo quận/huyện/xã/phường, xem thông tin trụ sở/dân số và chỉnh sửa trực tiếp cho quản trị viên |
| **Tìm tuyến Xe buýt (`/bus-search`)** | Tra cứu 184 tuyến và 5.052 điểm dừng, vẽ lộ trình tuyến buýt & chỉ đường đi bộ |
| **Bãi đỗ xe (`/parking`)** | Hiển thị sức chứa, hình thức thu phí, trạng thái 24/7, bảo vệ và nút chỉ đường OpenStreetMap |
| **Bản đồ Phản ánh (`/reports/map`)** | Xem phân bố điểm nóng phản ánh hiện trường theo trạng thái & mức độ khẩn cấp |
| **Du lịch, Di tích, Y tế & Giáo dục** | Bản đồ tra cứu `/tourism`, `/heritage`, `/healthcare`, `/education` |

---

## 3. Giao diện Điều hành Cán bộ & Phân quyền

- Khi đăng nhập, Web Portal gọi `GET /api/opencity/me/capabilities` để lấy vai trò và `unit_id` thực tế từ Gateway/Backend.
- Thanh điều hướng tự động ẩn/hiện các mục quản trị (`/admin`, `/reports/dashboard`, `/digital-wards`, v.v.) theo quyền của người dùng (việc kiểm tra quyền tại API Gateway và Backend vẫn là chốt chặn bảo mật cuối cùng).
- **SLA Dashboard (`/reports/dashboard`)**: Bảng theo dõi tiến độ xử lý phản ánh, cảnh báo hồ sơ sắp đến hạn 24h và quá hạn.

---

## 4. Lệnh Kiểm tra & Build

```bash
cd opencity-frontend
npm ci
npm run check:catalog    # Kiểm tra tính toàn vẹn services/catalog.json
npm run check:licenses   # Kiểm tra giấy phép toàn bộ npm packages
npm run build            # Kiểm tra TypeScript & đóng gói production (dist/)
```

## 5. Đọc màn hình theo việc người dùng làm

Mỗi file trong `src/pages/` là một quầy. Người dùng không cần biết tên file, nhưng người sửa code thì cần.

| Người dùng muốn | Mở trang | Cần đăng nhập? |
| --- | --- | --- |
| Tìm một dịch vụ trong 60 mục | `CatalogPage` | Không. Yêu thích lưu trên máy |
| Xem không khí, xe buýt, đỗ xe, xã/phường, du lịch, trường, bệnh viện | `AirQualityPage`, `BusSearchPage`, `ParkingPage`, `WardMapPage`, `TourismPage`, `EducationPage`, `HealthcarePage` | Không |
| Đọc tin hoặc gọi đường dây nóng | `BulletinsPage`, `HotlinesPage` | Không |
| Gửi phản ánh, kể cả trên bản đồ | `ReportsPage`, `ReportsMapPage` | Có |
| Đặt lịch, làm khảo sát, góp ý thủ tục hoặc doanh nghiệp | `AppointmentsPage`, `SurveysPage`, `AdministrativeFeedbackPage`, `BusinessFeedbackPage` | Có |
| Xem thông báo, nhóm, ý kiến cộng đồng | `NotificationsPage`, `CommunityGroupsPage`, `SocialFeedbackPage` | Có |
| Theo dõi hạn xử lý | `ReportsDashboardPage` | Điều phối viên hoặc quản trị |
| Sửa dữ liệu xã/phường, quản trị, truyền thông | `DigitalWardPage`, `AdminPage`, `CommunicationsPage` | Cán bộ đúng vai |

Menu ẩn mục khi người dùng không có quyền. Đó chỉ là sự lịch sự trên giao diện. Nếu ai đó gõ thẳng URL, Gateway và backend vẫn từ chối.

Đường kể đầy đủ, từ lúc bấm gửi đến lúc cán bộ nhận việc, nằm ở [Đọc hệ thống dễ hiểu](../guide/plain-language.md).
