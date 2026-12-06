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

# Đọc hệ thống dễ hiểu

<div class="oc-tldr" markdown="1">
<div class="oc-tldr-title">Đọc trang này trước</div>

OpenCity không phải một app duy nhất. Đó là **5 kho mã** làm 5 việc khác nhau, nói chuyện với nhau qua một cổng duy nhất. Trang này kể hệ thống bằng việc người dùng đang làm, rồi mới gắn tên kỹ thuật. Muốn dựng máy, xem [Khởi chạy Local Stack](../getting-started/local-setup.md).
</div>

## 1. Năm kho mã, năm việc

Hãy tưởng tượng một ủy ban nhân dân có năm phòng. Mỗi phòng là một repository. Không phòng nào ôm việc của phòng kia.

| Kho mã | Tưởng tượng | Việc thật | Người dùng có thấy không? |
| --- | --- | --- | --- |
| [`dxos-core`](../core/dxos-core.md) | Phòng bảo vệ + kho hồ sơ | Đăng nhập, kiểm tra thẻ, lưu dữ liệu, lưu ảnh, theo dõi trạng thái | Không. Chỉ mở hai cổng: đăng nhập `:8081` và cổng API `:8000` |
| [`opencity-backend`](../modules/backend-api.md) | Phòng nghiệp vụ đô thị | Phản ánh, không khí, xe buýt, đỗ xe, xã/phường, lịch hẹn, đường dây nóng | Không trực tiếp. Mọi lời gọi đi qua cổng `:8000/api/opencity/...` |
| [`opencity-ai`](../modules/ai-service.md) | Người đọc và người nghe tiếng Việt | Xếp loại phản ánh, đoán mức khẩn, tìm hồ sơ trùng, chép giọng nói thành chữ | Không. Chỉ backend gọi sang |
| [`opencity-frontend`](../modules/frontend-web.md) | Quầy giao dịch trên trình duyệt | Màn hình cho dân và cho cán bộ, bản đồ 2D/3D | Có. [opencity.id.vn](https://opencity.id.vn/) hoặc `localhost:3000` |
| [`opencity-mobile`](../modules/mobile-app.md) | Quầy giao dịch trên điện thoại | Cùng việc với web, thêm bản nháp khi mất mạng và bản đồ cầm tay | Có. Ứng dụng Android |

Ba tầng trong sơ đồ kiến trúc chỉ là cách gọi gọn:

- **Lớp 3** là thứ người ta chạm: web và Android.
- **Lớp 1** là khung dùng lại được cho thành phố khác: đăng nhập, cổng, kho, quy trình.
- **Lớp 2** là việc riêng của OpenCity: phản ánh, bản đồ Hà Nội, AI tiếng Việt.

Nếu ngày mai làm cổng cho một tỉnh khác, lớp 1 giữ nguyên. Lớp 2 và lớp 3 viết lại phần nghiệp vụ.

## 2. Một phản ánh đi qua hệ thống

Một người thấy cột điện nghiêng, mở app hoặc web, chụp ảnh và bấm gửi. Phía sau xảy ra đúng thứ tự này:

1. **App hỏi "bạn là ai?"**  
   Trình duyệt hoặc Android mở Keycloak (`dxos-core`, cổng `8081`). Người dùng đăng nhập. Keycloak trả một thẻ JWT. App không giữ mật khẩu.

2. **App gửi hồ sơ vào đúng một cửa.**  
   Ảnh, chữ và tọa độ đi tới `http://…:8000/api/opencity/reports`. Không có đường tắt vào database.

3. **Cổng gác đọc thẻ.**  
   Gateway kiểm tra chữ ký `RS256`. Đúng thì gắn thêm các dòng: bạn là ai (`X-DXOS-User`), thuộc địa phương nào (`X-DXOS-Tenant`), thuộc đội nào nếu là cán bộ (`X-DXOS-Unit`), có những quyền gì (`X-DXOS-Roles`). Rồi chuyển tiếp sang backend, bỏ tiền tố `/api/opencity`.

4. **Backend cất hồ sơ và hỏi AI.**  
   Ảnh vào SeaweedFS. Bản ghi vào Data Service. Quy trình `report-handling` bắt đầu ở trạng thái `submitted`. `opencity-ai` đọc câu chữ: việc này thuộc đội nào, có khẩn không, gần đó đã có ai báo chưa.

5. **Cán bộ nhìn thấy việc của mình.**  
   Điều phối viên thấy mọi hồ sơ trong địa phương và giao cho một đội (`unit_id`) cùng hạn `due_at`. Cán bộ đội đó mới thấy hồ sơ. Đội khác không thấy. Khi xong, trạng thái thành `resolved`. Mỗi lần đổi trạng thái đều được ghi lại: ai, lúc nào, ghi chú gì.

Muốn xem sơ đồ, mở [Kiến trúc 3 tầng](../architecture/overview.md). Muốn xem ai được làm gì, mở [OIDC và RBAC](../architecture/auth-rbac.md).

## 3. Việc nào cần đăng nhập?

Người dân có thể **xem** mà chưa cần tài khoản:

- tin và cảnh báo (`/bulletins`)
- đường dây nóng (`/hotlines`)
- không khí (`/air-quality/...`)
- xe buýt (`/bus/...`)
- bãi đỗ (`/parking`)
- ranh giới xã/phường (`/wards`)
- điểm du lịch (`/tourism`)
- trường, bệnh viện và tiện ích (`/facilities`)

Mọi việc **ghi** thì phải đăng nhập: gửi phản ánh, đặt lịch, khảo sát, thông báo của tôi, phản ánh thủ tục, kiến nghị doanh nghiệp.

Xem bản đồ không cần tài khoản. Bấm "Gửi" thì cần.

## 4. `dxos-core` đang giữ những gì

Chạy bằng Docker Compose. Năm việc, đừng trộn với nghiệp vụ OpenCity:

| Tên trong Compose | Nói thường | Cổng |
| --- | --- | --- |
| `identity` | Sổ tài khoản Keycloak, realm `dxos` | Máy bạn mở được: `8081` |
| `gateway` | Cửa duy nhất của API | Máy bạn mở được: `8000` |
| `data` | Tủ hồ sơ JSON theo từng địa phương, kèm nhật ký sửa | Chỉ mạng Docker |
| `object-store` | Kho ảnh SeaweedFS, bucket `dxos-objects` | Chỉ mạng Docker, cổng S3 `8333` |
| `workflow` | Sổ trạng thái. Hồ sơ phản ánh đi theo file `report-handling.json` | Chỉ mạng Docker |

Trạng thái phản ánh, nói cho dễ nhớ:

`mới gửi` → `đã giao đội` → `đang làm` → `xong`  
Giữa chừng có nhánh "xin chuyển đội". Điều phối viên đồng ý thì hồ sơ sang đội mới và đội cũ hết quyền xem.

Gateway biết backend nhờ biến `EXTRA_UPSTREAMS`: khóa `opencity` trỏ tới `http://opencity-backend:8000`. Vì vậy `GET /api/opencity/wards` thành `GET /wards` bên trong backend.

Chi tiết cổng, route công khai và cách gắn thêm service: [Lõi DX-OS Core](../core/dxos-core.md).

## 5. `opencity-backend` làm những việc người dân thấy

Mỗi nhóm việc là một file trong `app/api/routes/`. Đọc file đó khi muốn biết API nhận gì và trả gì.

| Người dùng đang làm | File route | Ghi chú dễ nhớ |
| --- | --- | --- |
| Gửi và theo dõi phản ánh | `reports.py` | Ảnh tối đa 10 MB, JPEG/PNG/WebP. Có gợi ý AI và bảng SLA |
| Xem tin, cảnh báo | `bulletins.py` | Xem công khai. Đăng tin thì cần quyền |
| Gọi đường dây nóng | `hotlines.py` | Danh bạ, app chỉ việc mở màn hình gọi |
| Xem không khí | `air_quality.py` | Số công khai. Nút đồng bộ WAQI chỉ cán bộ bấm |
| Tìm xe buýt, đi bộ tới trạm | `bus_search.py` | Dữ liệu OSM: tuyến và điểm dừng |
| Tìm chỗ đỗ | `parking.py` | Điểm đỗ gần vị trí |
| Xem xã/phường trên bản đồ | `ward.py` | GeoJSON ranh giới |
| Trường, bệnh viện, tiện ích | `facilities.py` | Lọc theo loại cơ sở |
| Điểm du lịch | `tourism.py` | Điểm OSM |
| Đặt lịch tiếp dân | `appointments.py` | Phải đăng nhập |
| Phản ánh thủ tục | `administrative_feedback.py` | Phải đăng nhập |
| Kiến nghị doanh nghiệp | `business_feedback.py` | Phải đăng nhập |
| Khảo sát | `surveys.py` | Phải đăng nhập để trả lời |
| Nhóm cộng đồng | `community.py` | Vào nhóm, viết bài |
| Phản ánh trên mạng xã hội | `social_feedback.py` | Ý kiến theo chủ đề |
| Hộp thư | `notifications.py` | Của đúng người đang đăng nhập |
| Trang quản trị | `admin.py` | Chỉ `admin` |

Swagger khi máy đang chạy: `http://localhost:8000/api/opencity/docs`.

Backend **không** tự kiểm tra JWT. Nó tin các header `X-DXOS-*` và chỉ nhận request có `X-Internal-Secret` đúng với Gateway. Gọi thẳng vào container backend sẽ bị từ chối.

## 6. `opencity-ai` trả lời hai câu

Không có màn hình. Backend hỏi, AI trả JSON.

**Đọc một phản ánh** (E5, một mô hình, ba câu trả lời: đơn vị, mức cần chú ý, báo trùng):

- Việc này giao đội nào? Hạ tầng, môi trường, giao thông, hay tiếp nhận chung.
- Khẩn đến mức nào? Cao, bình thường, thấp.
- Có hồ sơ cũ nào cùng ý và ở gần không? Kèm điểm giống nhau.

**Nghe một câu nói** (PhoWhisper tiếng Việt): file âm thanh vào, chữ tiếng Việt ra. App dùng chữ đó để điền sẵn tiêu đề và nội dung phản ánh.

Ví dụ người dân nói: "Cột điện trước cửa nhà tôi nghiêng, có dây điện chạm đất."  
AI nên nghiêng về đội hạ tầng và mức khẩn cao, vì có dấu hiệu mất an toàn. Người điều phối vẫn là người bấm giao việc. AI chỉ gợi ý.

Chi tiết mô hình và giấy phép: [Dịch vụ AI](../modules/ai-service.md).

## 7. Web đang có những màn hình nào

`opencity-frontend` là React. Mỗi màn hình là một file trong `src/pages/`.

**Dân mở được ngay**

- `CatalogPage` — 60 dịch vụ, 12 nhóm, tìm không dấu, ghim yêu thích trên máy
- `AirQualityPage`, `BusSearchPage`, `ParkingPage`, `WardMapPage`, `TourismPage`, `EducationPage`, `HealthcarePage`
- `BulletinsPage`, `HotlinesPage`

**Phải đăng nhập**

- `ReportsPage` và `ReportsMapPage` — gửi và xem phản ánh
- `AppointmentsPage`, `SurveysPage`, `AdministrativeFeedbackPage`, `BusinessFeedbackPage`
- `NotificationsPage`, `CommunityGroupsPage`, `SocialFeedbackPage`

**Chỉ cán bộ, menu tự ẩn nếu không đủ quyền**

- `ReportsDashboardPage` — SLA, việc sắp quá hạn 24 giờ và việc đã quá hạn
- `DigitalWardPage` — hồ sơ xã/phường
- `AdminPage` — quản trị
- `CommunicationsPage` — kênh truyền thông

Đăng nhập xong, Keycloak trả về `AuthCallback`. Menu nhìn vào `/me/capabilities` để biết hiện mục nào. Ẩn menu chỉ để đỡ rối. Chặn thật vẫn nằm ở Gateway và backend.

## 8. App Android khác web ở chỗ nào

Cùng lớp 3, cùng cổng API, cùng kiểu đăng nhập PKCE. Token nằm trong Android Keystore.

Phần app làm rõ hơn trên điện thoại:

- **Bản đồ một màn** (`MapScreen`): điểm đi, điểm đến, gợi ý ngay dưới ô đang gõ, ghim để kéo bản đồ chọn chỗ, nhà 3D, và khi có đường thì camera zoom vào đúng đoạn nối hai điểm.
- **Lối đi** (`GreenRouteScreen`): so sánh lộ trình ít ô nhiễm hơn với lộ trình ngắn nhất.
- **Mất mạng lúc đang viết phản ánh**: bản nháp nằm trên máy, gửi sau.
- **Nói thay vì gõ**: mic gửi tiếng nói sang AI, chữ điền lại vào form.
- **Đường dây nóng**: bấm số là mở app gọi của máy.

Các màn còn lại khớp với web: không khí, xe buýt, đỗ xe, du lịch, trường, bệnh viện, xã/phường, lịch hẹn, khảo sát, nhóm, thông báo.

Bản debug gọi máy tính qua `adb reverse` tới `127.0.0.1:8000` và `localhost:8081`. Đừng commit `local.properties`.

## 9. Sửa một tính năng thì mở repo nào

| Bạn muốn sửa | Mở |
| --- | --- |
| Chữ trên nút, thứ tự màn hình web | `opencity-frontend` |
| Chữ trên app, bản đồ điện thoại | `opencity-mobile` |
| API trả thiếu trường, luật SLA, dữ liệu bản đồ | `opencity-backend` |
| Câu AI phân loại sai, giọng nói ra chữ sai | `opencity-ai` |
| Đăng nhập lỗi, CORS, route công khai, trạng thái hồ sơ | `dxos-core` |
| Trang bạn đang đọc | `opencity-documents` |

Một tính năng hoàn chỉnh thường đụng hai repo: backend đổi API, web hoặc app đổi màn hình. Đừng nhét luật nghiệp vụ vào app. App chỉ hiển thị và gửi yêu cầu.

## 10. Câu hay gặp

**Vì sao web mở được mà gửi phản ánh thì 401?**  
Xem bản đồ là GET công khai. Gửi phản ánh cần JWT. Hãy đăng nhập, và luôn mở web bằng `http://localhost:3000`, không dùng `127.0.0.1`, vì Keycloak chỉ khai báo origin `localhost`.

**Vì sao cán bộ không thấy hồ sơ vừa được giao cho đội khác?**  
Đúng thiết kế. `reports_operator` chỉ thấy hồ sơ có `unit_id` của mình.

**AI đã giao việc chưa?**  
Chưa. AI ghi gợi ý. Điều phối viên bấm giao thì workflow mới chuyển trạng thái.

**Tài liệu này bỏ sót endpoint?**  
Danh sách đầy đủ và thử được nằm ở Swagger: `http://localhost:8000/api/opencity/docs` khi stack đang chạy. Trang này cố ý kể đường đi và chỗ sửa, không chép lại từng field.
