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

# Xác thực OIDC & Phân quyền RBAC

<div class="oc-tldr" markdown="1">
<div class="oc-tldr-title">Hiểu nhanh trong 30 giây</div>
Khi bạn đăng nhập trên Web hoặc Android, **Keycloak** sẽ cấp cho bạn một **"thẻ căn cước điện tử" (JWT Token)** có chữ ký chống giả mạo (`RS256`).
Mỗi lần bạn bấm gửi phản ánh hay xem thông báo, **API Gateway** sẽ soi tấm thẻ đó để trả lời 4 câu hỏi:
1. **Bạn là ai?** (`sub` → `X-DXOS-User`)
2. **Bạn ở thành phố/đơn vị thử nghiệm nào?** (`tenant_id` → `X-DXOS-Tenant`, mặc định `demo`)
3. **Bạn có quyền gì?** (`roles` → `X-DXOS-Roles`)
4. **Nếu là cán bộ, bạn thuộc đội nào?** (`unit_id` → `X-DXOS-Unit`)
</div>

---

## 1. Ba Cách Đăng nhập (OIDC Clients)

Trong realm `dxos` của Keycloak, hệ thống tách riêng 3 loại ứng dụng (`azp`):

| Client ID (`azp`) | Dùng cho ai? | Cơ chế bảo mật | Quyền gọi API |
| --- | --- | --- | --- |
| `dxos-web` | Người dùng Web (`opencity-frontend`) | Authorization Code + PKCE (`S256`) | Chỉ được gọi `/api/opencity/*` |
| `dxos-mobile` | Người dùng Android (`opencity-mobile`) | `AppAuth` + PKCE (`opencity://auth`), lưu token trong `Android Keystore` | Chỉ được gọi `/api/opencity/*` |
| `dxos-cli` | Script test (`smoke.py`, `smoke_app.py`) | Service / Direct Token | Được phép gọi cả `/api/data/*` và `/api/workflow/*` |

!!! tip "Tự đăng ký tài khoản công dân (`prompt=create`)"
    Cả Web và Android đều có nút **Đăng ký tài khoản mới**. Khi công dân tự đăng ký trên Keycloak, hệ thống tự động gán vai trò `citizen` và xếp vào địa phương mặc định `demo`.

---

## 2. Năm Bước Kiểm tra Token tại API Gateway

Mỗi request gửi lên Gateway (`http://localhost:8000`) đều đi qua quy trình kiểm tra nghiêm ngặt trong `dxos-core/gateway/app/main.py`:

<div class="oc-steps" markdown="0">
  <div class="oc-step">
    <div class="oc-step-num">1</div>
    <h4>Kiểm tra Bearer Header</h4>
    <p>Phải có <code>Authorization: Bearer &lt;token&gt;</code>. Thiếu hoặc sai định dạng sẽ bị từ chối ngay với mã <strong>401</strong>.</p>
  </div>
  <div class="oc-step">
    <div class="oc-step-num">2</div>
    <h4>Soi chữ ký RS256</h4>
    <p>Lấy khóa công khai (JWKS) từ Keycloak để xác minh token không bị sửa đổi, còn hạn (<code>exp</code>), đúng <code>iss</code> và <code>aud</code>.</p>
  </div>
  <div class="oc-step">
    <div class="oc-step-num">3</div>
    <h4>Kiểm tra ứng dụng (azp)</h4>
    <p>Token phải xuất phát từ client được cho phép (<code>dxos-web</code>, <code>dxos-mobile</code>, <code>dxos-cli</code>). Sai sẽ trả về <strong>403</strong>.</p>
  </div>
  <div class="oc-step">
    <div class="oc-step-num">4</div>
    <h4>Gán Tenant &amp; Unit</h4>
    <p>Đọc <code>tenant_id</code> (nếu token chưa có thì tự động gán <code>demo</code>) và kiểm tra <code>unit_id</code> hợp lệ để chống chèn ký tự lạ.</p>
  </div>
</div>

---

## 3. Bộ Header Nội bộ (`X-DXOS-*` & `X-Internal-Secret`)

Sau khi kiểm tra xong, Gateway **xóa sạch header cũ từ client** và gắn 5 header tin cậy trước khi chuyển xuống `opencity-backend`:

| Header | Ý nghĩa dễ hiểu | Giá trị mẫu |
| --- | --- | --- |
| `X-DXOS-User` | Mã định danh người dùng | `alice` hoặc `anonymous` |
| `X-DXOS-Tenant` | Mã địa phương / tổ chức | `demo` |
| `X-DXOS-Unit` | Đội/đơn vị trực thuộc (nếu là cán bộ) | `infrastructure`, `environment` |
| `X-DXOS-Roles` | Danh sách quyền của người dùng | `citizen` hoặc `reports_dispatcher` |
| `X-Internal-Secret` | Mật khẩu bí mật nội bộ giữa Gateway và Backend | Chuỗi bí mật trong `.env` |

!!! danger "Chống gọi tắt bỏ qua Gateway"
    Tất cả service nội bộ (`data`, `workflow`, `opencity-backend`) đều kiểm tra `X-Internal-Secret` bằng `hmac.compare_digest`. Nếu có ai gửi request thẳng tới backend mà không qua Gateway, hệ thống trả về `403` ngay lập tức.

---

## 4. Những API Nào Cho Phép Xem Công khai Không Cần Đăng nhập?

Để người dân có thể mở Web/App xem bản đồ không khí, tìm tuyến xe buýt hay tra cứu đường dây nóng **ngay lập tức mà chưa cần đăng nhập**, Gateway mở danh sách **Public GET Allowlist**:

- **Tin tức & Liên hệ**: `GET /bulletins`, `GET /bulletins/{id}`, `GET /hotlines`
- **Môi trường**: `GET /air-quality/summary`, `GET /air-quality/stations`, `GET /air-quality/stations/{id}`
- **Giao thông & Đỗ xe**: `GET /bus/routes`, `GET /bus/stops`, `GET /bus/find`, `GET /bus/walk-route`, `GET /parking`
- **Bản đồ & Tiện ích**: `GET /wards`, `GET /wards/{id}`, `GET /tourism`, `GET /facilities`

Mọi thao tác **tạo/sửa/xóa** (`POST`, `PUT`, `PATCH`, `DELETE`) hoặc dữ liệu **cá nhân** (`/reports`, `/notifications`, `/appointments`, `/me/capabilities`) đều **bắt buộc phải đăng nhập**.

---

## 5. Phân quyền Cán bộ theo Đội (`unit_id`)

Trong quy trình xử lý phản ánh hiện trường, quyền nhìn thấy hồ sơ được bảo vệ chặt chẽ theo từng cấp:

| Vai trò | Nhìn thấy những hồ sơ nào? | Làm được gì? |
| --- | --- | --- |
| **Công dân (`citizen`)** | Hồ sơ do chính mình gửi | Tạo phản ánh mới, xem tiến độ xử lý |
| **Điều phối viên (`reports_dispatcher`)** | **Tất cả** hồ sơ trong địa phương (`tenant`) | Xem gợi ý AI, giao việc cho đơn vị (`unit_id`) và đặt hạn (`due_at`) |
| **Cán bộ đơn vị (`reports_operator`)** | **Chỉ** hồ sơ đang được giao đúng `unit_id` của mình | Tiếp nhận, cập nhật tiến độ, xin chuyển đơn vị hoặc hoàn tất |
| **Quản trị viên (`admin`)** | Toàn bộ hệ thống | Toàn quyền quản trị trên `/admin` và mọi phân hệ |

> Khi Điều phối viên chuyển một hồ sơ từ đội *Hạ tầng* sang đội *Môi trường*, đội *Hạ tầng* sẽ **tự động mất quyền xem** hồ sơ đó ngay lập tức.
