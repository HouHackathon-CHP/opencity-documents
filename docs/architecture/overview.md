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

# Kiến trúc 3 tầng & AI

<div class="oc-tldr" markdown="1">
<div class="oc-tldr-title">Hiểu nhanh trong 30 giây</div>
Hãy hình dung toàn bộ hệ thống giống như **một nhà hàng chuyên nghiệp**:
- **Lớp 3 (Web & Mobile)** là *thực đơn và bàn ăn* nơi khách hàng (công dân) thao tác.
- **Lớp 1 — Cửa ngõ (`Keycloak` & `Gateway`)** là *bảo vệ & lễ tân*: kiểm tra vé vào cửa xem bạn là ai, thuộc thành phố nào, rồi mới cho đi tiếp.
- **Lớp 2 (`opencity-backend` & `opencity-ai`)** là *đầu bếp*: xử lý nghiệp vụ đô thị, đọc hiểu tiếng Việt và tính toán lộ trình.
- **Lớp 1 — Lõi lưu trữ (`Data`, `Workflow`)** là *kho nguyên liệu và sổ ghi chép*: cất giữ ảnh, dữ liệu và lịch sử xử lý an toàn.
</div>

---

## 1. Sơ đồ Tổng thể & Ranh giới Mạng

```mermaid
flowchart TB
    subgraph Clients["Lớp 3 — Ứng dụng Đầu cuối (Người dùng truy cập trực tiếp)"]
        WEB["opencity-frontend\nWeb Portal (React 19 + MapLibre GL)"]
        MOB["opencity-mobile\nAndroid App (Kotlin + Compose)"]
    end

    subgraph Edge["Lớp 1 — Cửa ngõ Bảo mật (Mở cổng công khai)"]
        KC["Keycloak 26.4 (:8081)\nCấp thẻ đăng nhập (OIDC + PKCE)"]
        GW["API Gateway (:8000)\nKiểm tra thẻ JWT & Phân luồng"]
    end

    subgraph Domain["Lớp 2 — Nghiệp vụ Đô thị & AI (Chỉ chạy mạng nội bộ)"]
        API["opencity-backend\nFastAPI + SQLite + WAQI / OSM"]
        AI["opencity-ai\nPhoBERT Multi-Task + Wav2Vec2 ASR"]
    end

    subgraph Core["Lớp 1 — Dịch vụ Lõi Nội bộ (Chỉ chạy mạng nội bộ)"]
        DATA["Data Service\nPostgreSQL 16 + SeaweedFS S3"]
        WF["Workflow Service\nMáy trạng thái JSON"]
        INS["Insight Service\nPhân loại văn bản nhanh"]
    end

    WEB & MOB -->|1. Đăng nhập lấy token| KC
    WEB & MOB -->|2. Gửi request kèm token| GW
    GW -->|3. Kiểm tra chữ ký| KC
    GW -->|4. Chuyển vào nghiệp vụ| API
    API -->|5. Nhờ AI phân tích| AI
    API -->|6. Lưu dữ liệu & trạng thái| DATA & WF
    API -->|Gợi ý nhanh| INS
```

---

## 2. Nhiệm vụ và Giới hạn của Từng Tầng

Để hệ thống dễ bảo trì và không bị rối mã nguồn, mỗi tầng có một "luật chơi" nghiêm ngặt:

| Tầng | Repository | Làm những việc gì? | Điều gì bị **CẤM** ở tầng này? |
| --- | --- | --- | --- |
| **Lớp 1 · Lõi nền tảng** | `dxos-core` | Đăng nhập SSO, kiểm tra JWT, lưu bản ghi JSON, lưu file ảnh S3, quản lý trạng thái quy trình | **Không được chứa** từ ngữ hay quy tắc riêng của OpenCity (như "ổ gà", "xe buýt", "AQI") |
| **Lớp 2 · Nghiệp vụ** | `opencity-backend` | Xử lý phản ánh SLA, đồng bộ WAQI, bản đồ 126 xã/phường, xe buýt, TTHC, đặt lịch | **Không được mở cổng** trực tiếp ra ngoài; mọi request phải đi qua Gateway |
| **Lớp 2 · Trí tuệ nhân tạo** | `opencity-ai` | Phân loại đơn vị, đánh giá khẩn cấp, phát hiện trùng lặp GPS, chuyển giọng nói thành chữ | Không trực tiếp giữ dữ liệu người dùng lâu dài |
| **Lớp 3 · Giao diện** | `opencity-frontend`, `opencity-mobile` | Hiển thị bản đồ 2D/3D, biểu mẫu, bảng điều khiển cho người dân & cán bộ | Không giữ mật khẩu bí mật (`client_secret`), không gọi thẳng vào DB hay service nội bộ |

---

## 3. Ba Nguyên tắc Bảo vệ Hệ thống

### 3.1. Chỉ có 1 Cửa ngõ Duy nhất (Single API Entry)
Trên mạng Internet, người dùng và trình duyệt **chỉ nhìn thấy** Cổng Web, Keycloak (`:8081`) và API Gateway (`:8000`). Toàn bộ cơ sở dữ liệu (`PostgreSQL`, `SQLite`), kho ảnh (`SeaweedFS`), `opencity-backend` và `opencity-ai` đều nằm ẩn trong mạng nội bộ Docker.

### 3.2. Chống giả mạo danh tính (`X-DXOS-*` & `X-Internal-Secret`)
Nếu một kẻ xấu cố tình tự gửi header giả dạng như `X-DXOS-Roles: admin` từ trình duyệt:
1. **API Gateway** sẽ **xóa sạch** mọi header `X-DXOS-*` do bên ngoài gửi lên.
2. Gateway tự giải mã chữ ký JWT `RS256` từ Keycloak, lấy đúng vai trò thật của người dùng rồi mới gắn lại các header `X-DXOS-*` kèm mật khẩu nội bộ `X-Internal-Secret`.
3. `opencity-backend` và các service lõi chỉ chấp nhận request khi `X-Internal-Secret` khớp chính xác; nếu không sẽ trả về lỗi `403`.

### 3.3. Chặn gọi tắt vào Lõi
Trình duyệt Web (`dxos-web`) và điện thoại (`dxos-mobile`) chỉ được phép gọi vào `/api/opencity/...`. Nếu cố tình gọi thẳng vào `/api/data/...` hay `/api/workflow/...`, Gateway sẽ chặn lại ngay với mã `403`.

---

## 4. Mở rộng cho Nhiều Tỉnh/Thành phố (Multi-Tenancy)

Nhờ tách Lớp 1 (`dxos-core`) khỏi Lớp 2 (`opencity-backend`), khi muốn triển khai cho một địa phương mới (ví dụ Đà Nẵng hay TP.HCM):
- Không cần cài lại hệ thống lõi mới; chỉ cần tạo thêm một mã địa phương (`tenant_id`) trong Keycloak.
- Mọi dữ liệu phản ánh, thông báo, lịch hẹn đều tự động tách biệt theo `X-DXOS-Tenant`, địa phương này không thể nhìn thấy dữ liệu của địa phương khác.
- Nếu cần thêm một ứng dụng mới ngoài OpenCity (ví dụ Quản lý Nông nghiệp), chỉ cần đăng ký thêm vào biến `EXTRA_UPSTREAMS` của Gateway.
