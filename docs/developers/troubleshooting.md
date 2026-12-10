<!-- SPDX-FileCopyrightText: 2026 HouHackathon-CHP
     SPDX-License-Identifier: Apache-2.0 -->
# Lỗi thường gặp và giới hạn v1

## Đọc lỗi theo lớp

| Mã / triệu chứng | Nguyên nhân thường gặp | Cách xử lý |
| --- | --- | --- |
| 401 / Bearer token required | Thiếu token, sai loại token, hết hạn, sai realm/issuer | Lấy access token mới đúng môi trường; kiểm tra OIDC client |
| 403 Tenant admin required | Tài khoản chỉ có `tenant_admin` hoặc thiếu realm role `admin` | Dùng người quản lý gói đúng tenant; không tăng quyền người dùng nghiệp vụ chỉ để bấm nút |
| 403 Use an application API for this client | JWT web gọi route thô `/api/data` hoặc `/api/workflow` | Gọi `/api/apps` cho gói; domain API cho backend; dùng credential backend theo scope |
| 404 Case not found | Sai ID, khác tenant hoặc không có read access | Kiểm tra claim tenant và read role; 404 cố ý không tiết lộ hồ sơ |
| 409 Package disabled | Gói đã tắt nhưng đang lấy active form/tạo mới | Admin cài lại để bật; hồ sơ cũ vẫn giữ |
| 409 Package version is immutable | Đổi nội dung nhưng giữ version đã cài | Tăng version, build lại bundle |
| 409 Idempotency key already used | Dùng lại key với payload khác | Retry giữ nguyên key/payload; yêu cầu mới dùng key mới |
| 409 Action is not valid / Select one active task | State đã đổi hoặc có nhiều task cùng action | Tải lại detail; lấy `allowed_actions`, chọn `task_id` |
| 403 Starter cannot perform this action | Người tạo đang tự duyệt | Đăng nhập người xử lý khác có role phù hợp |
| 422 extra_forbidden / unsupported attributes | Thêm key không được hỗ trợ hoặc dùng nhầm định dạng | Đối chiếu [bảng trường](package-reference.md); không thêm `backend_url`, `tenant_id`, `minimum` tùy ý |
| 422 Each model must have exactly one form | Form thiếu/dư key | Cho tập key forms bằng manifest.models |
| 422 Workflow definitions must match model references | Workflow thiếu/dư | Cho tập key workflows bằng các model.workflow được dùng |
| 422 Invalid type for days | Gửi `"2"` hoặc `true` thay integer | Gửi số JSON `2`; Core không ép kiểu |
| 422 Invalid length / Missing field | Chuỗi required trống hoặc bỏ key bắt buộc | Gửi đủ form đã ghim; PATCH không merge |
| 422 Unsupported BPMN element | XML có extensions/service task/BPMNDI | Dùng [allowlist](bpmn-reference.md); không upload nguyên export modeler chưa làm sạch |
| 422 decision condition | Condition dùng outcome hoặc expression ngoài ngữ pháp | Dùng `${decision == 'approve'}` với action đã khai báo |
| 503 Flowable unavailable | Engine chưa cấu hình/khởi động, timeout | Kiểm tra service; lưu `detail.case_id`, retry có key hoặc reconcile |
| Connection 409 resource conflict | Resource đã thuộc app khác trong tenant | Chọn namespace tài nguyên đúng; không chiếm binding của ứng dụng khác |
| Connection 410 disabled | Gateway đã tìm được đăng ký nhưng bị tắt | Admin enable; không trông đợi fallback route cũ vượt disable |
| Validate được nhưng route backend 503 | Chưa deploy container hoặc DNS/cổng sai | Kiểm tra `{id}-backend:{backend_port}` trên mạng của Gateway |

HTTP error thường có envelope `{"detail":...}`. Lỗi Pydantic có `detail` là array với `loc`, `msg`, `type`; lỗi ngữ nghĩa có thể là string; lỗi start BPMN có thể chứa object với `case_id`, `message`. Client không nên ép mọi lỗi thành một kiểu string duy nhất.

## Ví dụ sai có chủ đích

```json
{"type":"integer","label":"Số ngày","minimum":1}
```

Sai vì FieldSpec chưa hỗ trợ `minimum`; xóa key không đồng nghĩa Core sẽ tự kiểm tra số dương. Nếu số ngày phải dương, ứng dụng cần validation nghiệp vụ phù hợp hoặc dùng choices string khi tập giá trị hữu hạn.

```json
{"payload":{"reason":"Nghỉ phép","days":"2"}}
```

Sai với mẫu xin nghỉ vì `days` là integer. Đổi thành `2`. Nếu bỏ một field tùy chọn thì bỏ key; đừng thay bằng `null`.

```json
{"leave":{"engine":"flowable","xml_file":"leave.bpmn","tasks":{}}}
```

Đây không phải workflow API hợp lệ: `xml_file` chỉ là tiện ích loader trên đĩa, thiếu `xml`, và tasks không được rỗng. Dùng loader/bundle mẫu thay vì gửi đường dẫn local lên server.

## Danh sách tự kiểm trước khi phát hành

1. Kiểm tra định dạng/version và key liên kết; chạy validator offline và `/packages/validate`.
2. Cài vào tenant thử nghiệm; với BPMN kiểm tra engine deployment thật.
3. Đi hết nhánh thành công/từ chối; kiểm tra timer/song song nếu dùng.
4. Thử tài khoản thiếu role, người tạo tự duyệt, user cùng/khác tenant.
5. Kiểm tra idempotency, sửa payload đầy đủ, version mới không làm đổi case cũ.
6. Disable/reinstall; giữ được dữ liệu và history.
7. Với connection: kiểm tra scope, resource, public GET, revoke/disable và backend secret.

Đây là kiểm tra hợp đồng nghiệp vụ, không phải cam kết Core tự suy ra mọi quy tắc từ tên trường. Khi ngữ pháp khai báo không diễn đạt được yêu cầu, chọn [ứng dụng backend riêng](connections.md).
