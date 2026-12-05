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

# Lõi DX-OS Core (`dxos-core`)

<div class="oc-tldr" markdown="1">
<div class="oc-tldr-title">Hiểu nhanh trong 30 giây</div>
Hãy xem `dxos-core` là **bộ máy nền tảng dùng chung** chạy bằng Docker Compose. Nó lo 5 việc thiết yếu mà hệ thống nào cũng cần:
1. **Keycloak (`identity`)**: Quản lý tài khoản & đăng nhập.
2. **API Gateway (`gateway`)**: Cổng gác bảo mật duy nhất.
3. **Data Service + SeaweedFS (`data`)**: Kho lưu dữ liệu JSON & file ảnh.
4. **Workflow Engine (`workflow`)**: Quản lý các bước trạng thái (Mới → Đang làm → Xong).
5. **Insight Service (`insight`)**: Gợi ý phân loại văn bản nhanh.
</div>

---

## 1. Chi tiết 6 Thành phần Trong `dxos-core`

| Dịch vụ | Công nghệ | Cổng | Lưu trữ | Vai trò cụ thể |
| --- | --- | --- | --- | --- |
| **Identity (SSO)** | Keycloak `26.4.0` | Public `:8081` | PostgreSQL (`dxos_identity`) | Quản lý user, realm `dxos`, OIDC + PKCE và các nhóm quyền |
| **API Gateway** | FastAPI + PyJWT | Public `:8000` | Không lưu trạng thái | Điểm vào duy nhất, verify JWT `RS256`, CORS, Public GET, tiêm `X-DXOS-*` |
| **Data Service** | FastAPI + SQLAlchemy + boto3 | Nội bộ `:8000` | PostgreSQL (`dxos_data`) + S3 | Lưu bản ghi JSON theo tenant, lưu lịch sử sửa đổi (audit log) và tệp đính kèm |
| **Object Storage** | SeaweedFS `4.48` | Nội bộ `:8333` | Volume `seaweedfs_data` | Lưu ảnh hiện trường và tài liệu đính kèm trong bucket `dxos-objects` |
| **Workflow Engine** | FastAPI + SQLAlchemy | Nội bộ `:8000` | PostgreSQL (`dxos_workflow`) | Thực thi chuyển trạng thái theo file JSON (`definitions/report-handling.json`) |
| **Insight Service** | FastAPI + Python stdlib | Nội bộ `:8000` | Không lưu trạng thái | Gợi ý phân loại nhanh bằng Naive Bayes + TF-IDF cosine similarity |

---

## 2. Cách Gắn Backend Nghiệp vụ vào Lõi (`EXTRA_UPSTREAMS`)

Để `dxos-core` biết cách chuyển các request `/api/opencity/...` sang `opencity-backend`, Gateway sử dụng biến môi trường `EXTRA_UPSTREAMS`:

```yaml
gateway:
  environment:
    EXTRA_UPSTREAMS: '{"opencity":"http://opencity-backend:8000"}'
```

- Tên service chỉ gồm chữ thường, số, `-` hoặc `_` (`^[a-z][a-z0-9_-]{0,31}$`) và không được trùng với `data` hoặc `workflow`.
- Khi người dùng gọi `GET /api/opencity/wards`, Gateway tự động xác thực rồi chuyển tiếp thành `GET http://opencity-backend:8000/wards`.

---

## 3. Cấu hình Route Công khai (`PUBLIC_GET_ROUTES`)

Gateway kiểm tra chặt chẽ cấu hình này ngay khi khởi động:
- Chỉ áp dụng cho service nằm trong `EXTRA_UPSTREAMS` (tuyệt đối không cho phép mở public cho `data` hay `workflow`).
- Hỗ trợ tham số `{id}` trong đường dẫn (ví dụ `bulletins/{id}`, `wards/{id}`).

```json
{
  "opencity": {
    "tenant": "demo",
    "paths": [
      "bulletins",
      "bulletins/{id}",
      "hotlines",
      "air-quality/summary",
      "air-quality/stations",
      "air-quality/stations/{id}",
      "bus/routes",
      "bus/stops",
      "bus/find",
      "bus/walk-route",
      "tourism",
      "facilities",
      "parking",
      "wards",
      "wards/{id}"
    ]
  }
}
```

---

## 4. Vòng đời Một Hồ sơ trong Workflow Engine (`report-handling`)

Sơ đồ dưới đây mô tả các trạng thái hợp lệ mà `workflow` service cho phép chuyển đổi:

```mermaid
stateDiagram-v2
    [*] --> submitted: Công dân gửi phản ánh
    submitted --> assigned: Điều phối viên giao unit_id & hạn due_at
    assigned --> in_progress: Cán bộ đơn vị bấm Tiếp nhận
    in_progress --> transfer_requested: Đề nghị chuyển sang đơn vị khác
    transfer_requested --> assigned: Điều phối viên duyệt chuyển
    transfer_requested --> in_progress: Điều phối viên từ chối chuyển
    in_progress --> resolved: Hoàn tất xử lý
    resolved --> [*]
```

Mọi thao tác chuyển trạng thái đều lưu lại vết bất biến trong PostgreSQL (`dxos_workflow`): ai thực hiện, vào lúc nào và ghi chú kèm theo.

## 5. Đọc lõi như đang hỏi đường

| Bạn đang bí | Nhìn vào |
| --- | --- |
| Đăng nhập được trên web nhưng app báo sai địa chỉ | Keycloak, realm `dxos`, cổng `8081`. Web phải là `localhost:3000`. App debug phải reverse `8081` |
| API trả 401 | Thiếu hoặc hết hạn JWT. Việc xem công khai thì không cần thẻ. Việc gửi thì cần |
| API trả 403 dù đã đăng nhập | Hoặc sai vai trò, hoặc request đi thẳng vào backend và thiếu `X-Internal-Secret` |
| Ảnh phản ánh không hiện | SeaweedFS, bucket `dxos-objects`. File nằm ở object store, hồ sơ chỉ giữ đường dẫn |
| Cán bộ không thấy hồ sơ | Workflow và `unit_id`. Đội không được giao thì không được xem |
| Muốn thêm một service mới vào cùng cổng 8000 | Thêm khóa trong `EXTRA_UPSTREAMS`, rồi chỉ gọi qua `/api/<khóa>/...` |

Lõi không biết "cột điện" hay "xe buýt" là gì. Nó biết người, tệp, và trạng thái. Phần đô thị nằm ở backend.

[Đọc hệ thống dễ hiểu](../guide/plain-language.md) đặt lõi này vào đúng chỗ trong năm kho mã.
