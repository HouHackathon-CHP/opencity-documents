<!-- SPDX-FileCopyrightText: 2026 HouHackathon-CHP
     SPDX-License-Identifier: Apache-2.0 -->
# API và vòng đời gói nghiệp vụ

Mọi đường dẫn dưới đây tính từ Gateway, ví dụ `http://localhost:8000`. Gửi `Authorization: Bearer <access_token>`; JSON request thêm `Content-Type: application/json`. Tenant lấy từ token đã xác thực. Không gọi trực tiếp cổng container và không gửi `X-Internal-Secret` từ frontend.

## Tài khoản và quyền

Quản lý gói hiện kiểm tra **realm role `admin`** trong cùng tenant. `tenant_admin` dùng cho facade quản trị nhân sự không tự thay thế role này. Người dùng thao tác case theo model roles và workflow roles. Role không được tạo bởi manifest. `admin` không vượt kiểm tra task role hoặc `different_from_starter` khi thực hiện action.

JWT của web/mobile gọi `/api/apps/...`. Các route thô `/api/data`, `/api/workflow` với JWT người dùng bị giới hạn cho client `dxos-cli`; không chuyển giao diện web sang `/api/workflow/apps` để né phân quyền. Credential `dxapp.*` có tuyến khác được ghi ở [connection](connections.md).

## API cài đặt

| Method và path | Body / query | Thành công | Quyền |
| --- | --- | --- | --- |
| `POST /api/apps/packages/validate` | Bundle | 200: `valid`, `id`, `version` | `admin` |
| `POST /api/apps/packages` | Bundle | 201: `id`, `version`, `enabled` | `admin` |
| `GET /api/apps/packages` | Không | 200: array gói và model được cấp quyền | Model role hoặc admin; trong tenant |
| `POST /api/apps/packages/{package}/disable` | Không | 200: `id`, `enabled:false` | `admin` |
| `GET /api/apps/packages/{package}/models/{model}/form` | Không | 200: `package`, `version`, `model`, `fields` | Bất kỳ role tạo/đọc/sửa của model hoặc admin |
| `POST /api/apps/reconcile` | Không | 200: array kết quả từng case BPMN | `admin` |

Không có API xóa sạch/uninstall package ở v1. Disable là ngừng tạo mới, không xóa dữ liệu, không dừng mọi process đang chạy.

## API hồ sơ

| Method và path | Body / query | Thành công |
| --- | --- | --- |
| `POST /api/apps/packages/{package}/models/{model}/cases` | `{"payload":{...}}`; tùy chọn header `Idempotency-Key` | 201: case |
| `GET /api/apps/cases` | `package` tùy chọn; `offset` ≥0 mặc định 0; `limit` 1–200 mặc định 50 | 200: array case được phép đọc, mới nhất trước |
| `GET /api/apps/cases/{id}` | Không | 200: chi tiết, form ghim, permissions, history và workflow/BPMN |
| `PATCH /api/apps/cases/{id}` | `{"payload":{...}}` | 200: case với payload mới |
| `POST /api/apps/cases/{id}/actions/{action}` | Không cần body; `task_id` tùy chọn cho BPMN | 200: case sau thao tác; BPMN có snapshot |
| `POST /api/apps/cases/{id}/tasks/{task_id}/delegate` | `{"user":"<Keycloak-sub>"}` | 200: snapshot BPMN |
| `POST /api/apps/cases/{id}/tasks/{task_id}/resolve` | Không | 200: snapshot BPMN |

**PATCH thay toàn bộ payload**, không merge từng key. Gửi lại đủ các trường required theo form của case; không tự dùng form của version mới. Delegate/resolve chỉ dành cho BPMN.

### Response cơ bản

```json
{
  "id":"<case-uuid>", "package":"leave-request", "version":"1.0.0",
  "model":"request", "owner":"<keycloak-sub>",
  "payload":{"reason":"Family leave","days":2},
  "state":"submitted", "created_at":"<ISO-8601 timestamp>"
}
```

`GET detail` bổ sung `form`, `permissions.edit`, `history` (actor/action/details/created_at). JSON engine trả `workflow.engine="json"`, `workflow.completed`, `workflow.tasks[*].allowed_actions`. Flowable trả `bpmn` (process_id/state/completed/tasks) và `engine_history`.

Đọc `allowed_actions` để hiển thị nút, `can_resolve_delegation` để hiển thị thao tác resolve. Backend vẫn kiểm quyền tại thời điểm gọi; danh sách nút không thay thế authorization.

## Vòng đời và phiên bản

```mermaid
flowchart LR
    A[Viết tệp] --> B[Validate]
    B --> C[Install revision]
    C --> D[Tạo case ghim version]
    D --> E[Xử lý và ghi audit]
    C --> F[Disable]
    F --> G[Chặn case mới]
    F --> E
```

- Khóa revision: `(tenant, package.id, version)`. Cùng khóa mà nội dung chuẩn hóa khác → **409**, phải dùng version mới.
- Cài lại cùng nội dung/version bật lại gói. Gói có thể chọn lại revision cũ bằng reinstall; **không có kiểm tra bắt buộc version tăng** như connection Registry. Trong quy trình phát hành, hãy tăng version khi sửa và kiểm soát rollback có chủ đích.
- Case ghim form/quyền/workflow của revision lúc tạo. Cài version 2 không đổi hồ sơ version 1; không có migration payload tự động.
- Disable chặn lấy active form và tạo mới bằng **409**, nhưng đọc/sửa/action hồ sơ cũ tiếp tục theo policy đã ghim.
- Với BPMN, install deploy định nghĩa lên Flowable. Không cần restart Core khi cài gói thuộc ngữ pháp đã hỗ trợ; đổi origin OAuth hoặc hạ tầng vẫn cần cấu hình vận hành.

## Idempotency và phục hồi engine

`Idempotency-Key` dài tối đa 128 ký tự, phạm vi tenant + user + package + model + key. Nên tạo UUID cho mỗi yêu cầu nghiệp vụ mới và giữ key khi retry. Cùng key/payload trả cùng case; khác payload → 409. Endpoint vẫn yêu cầu gói đang enabled và payload hợp lệ; đây không phải endpoint bypass disable. Nếu payload case đã sửa sau đó, retry payload cũ có thể bị 409.

Nếu Flowable lỗi sau khi case đã được ghi, response có thể là 503 với `detail.case_id`. Không tạo lại tùy tiện với key mới. Lưu ID và key, kiểm tra case rồi cho admin gọi `/api/apps/reconcile` sau khi engine hoạt động. Runtime tìm process theo business key trước khi thử start, giảm rủi ro nhân đôi. Reconcile trả kết quả riêng từng case; HTTP 200 không đồng nghĩa tất cả phần tử `ok:true`.

List case có thể trả `engine_status:"unavailable"` khi engine lỗi503; detail/action có thể thất bại. UI phải phân biệt lỗi tải snapshot với hồ sơ không tồn tại.

## Ủy quyền task

1. Người nhận phải cùng tenant, có task role và quyền đọc model; họ cần đã xác thực qua API gói để Core ghi nhận principal.
2. Người giao phải đang có quyền task; không giao cho chính mình hoặc người tạo nếu có cờ chống tự duyệt.
3. Dùng `user` là claim `sub`, không phải username/email.
4. Khi delegation đang pending, người nhận gọi resolve; không complete action ngay.
5. Sau resolve, task về người giao để hoàn tất. Lấy lại snapshot trước mỗi bước.

## Mã lỗi

401: thiếu/token sai; 403: thiếu quyền hoặc vi phạm policy; 404: không tồn tại/không được nhìn thấy; 409: xung đột version/state/idempotency/disable; 422: dữ liệu khai báo/payload sai; 503: engine không cấu hình hoặc không khả dụng. Xem [bảng lỗi có cách sửa](troubleshooting.md).
