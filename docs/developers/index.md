<!-- SPDX-FileCopyrightText: 2026 HouHackathon-CHP
     SPDX-License-Identifier: Apache-2.0 -->
# Sổ tay lập trình DX-OS Core

Tài liệu này dành cho người muốn **tự xây dựng một nghiệp vụ trên Core**: chọn cách kết nối, viết tệp khai báo, kiểm tra, cài đặt và gọi API. Các bảng trường mô tả hành vi đã có trong **Core 1.4.0**, đối chiếu commit [`6320b96`](https://github.com/HouHackathon-CHP/dxos-core/tree/6320b96c3c6173ce0817eaa5da9f717f51df894c). Không coi một trường chưa được hỗ trợ là tính năng dự kiến tự hoạt động.

## Chọn cách tích hợp

| | Gói khai báo: `dxos.bizapp.v1` | Ứng dụng kết nối: `dxos.connection.v1` |
| --- | --- | --- |
| Phù hợp | Biểu mẫu, hồ sơ, chuyển trạng thái, phê duyệt | Logic chuyên ngành, bản đồ, dữ liệu ngoài, API tùy biến |
| Backend nghiệp vụ | Dùng runtime có sẵn của Core | Bạn tự xây dựng và triển khai |
| Tệp | 3 JSON; thêm BPMN nếu dùng Flowable | Một manifest kết nối; mã ứng dụng và cấu hình triển khai riêng |
| Dữ liệu | Core kiểm tra payload theo form và lưu hồ sơ | Backend kiểm tra dữ liệu trước khi gọi dịch vụ Core |
| Giao diện | Tự xây hoặc dùng client chung có hỗ trợ form | Tự xây web/mobile |
| API đăng ký | `POST /api/apps/packages` | `POST /api/connections/applications` |
| Ví dụ thật | ProcureFlow | OpenCity |

**Core là headless.** Cài manifest không tự tạo một website hoàn chỉnh, không cài container của ứng dụng kết nối và không tự tạo tài khoản/role Keycloak. Hai cách có thể phối hợp: một backend kết nối được cấp scope tạo/đọc hồ sơ của một gói đã cài.

## Lộ trình đọc

1. [Bài đầu tiên: gói xin nghỉ](quickstart.md) — từ thư mục trống đến một hồ sơ được duyệt.
2. [Đặc tả manifest, form và JSON workflow](package-reference.md) — tra cứu từng trường và quy tắc liên kết.
3. [Đặc tả BPMN](bpmn-reference.md) — thêm rẽ nhánh, song song, timer và chính sách task.
4. [API và vòng đời gói](runtime-api.md) — token, quyền, phiên bản, idempotency, ủy quyền.
5. [Ứng dụng có backend riêng](connections.md) — Registry, scope, credential và định tuyến.
6. [Đọc gói ProcureFlow](procureflow.md) — một ví dụ có nhiều bước và giao diện riêng.
7. [Lỗi và giới hạn](troubleshooting.md) — phân biệt lỗi cấu trúc, ngữ nghĩa, quyền và engine.

## Từ vựng

| Tên | Ý nghĩa |
| --- | --- |
| Tenant | Phạm vi tổ chức, lấy từ danh tính đã được Gateway xác thực; không lấy tùy ý từ payload |
| Package | Gói khai báo có `id`, `version`, các model/form/workflow |
| Model | Loại hồ sơ trong gói, ví dụ `request`; **không** phải câu lệnh tạo bảng SQL |
| Form | Schema các trường payload của một model |
| Workflow | Quy tắc chuyển trạng thái JSON hoặc đặc tả BPMN chạy qua Flowable |
| Case | Một hồ sơ thực tế, ghim vào phiên bản gói khi tạo |
| Task | Công việc đang chờ trong một instance BPMN; `task_id` runtime khác `key` trong XML |
| Action / outcome | Tên thao tác gửi lên API / trạng thái kết quả của thao tác |
| Bundle | JSON cuối cùng gồm `manifest`, `forms`, `workflows`; XML đã được nhúng |
| Connection | Đăng ký một ứng dụng có backend độc lập trong Registry |

## Cú pháp và quy ước chung

- JSON UTF-8 chuẩn: tên thuộc tính trong dấu ngoặc kép, không comment, không dấu phẩy thừa.
- Kiểu dữ liệu được kiểm tra chặt: `2` khác `"2"`, `true` khác `1`.
- Các model khai báo chặt từ chối thuộc tính ngoài đặc tả; không thêm `$schema`, `tenant_id`, `backend_url` vào manifest gửi lên API.
- “Bắt buộc” nghĩa là phải có key. “Mặc định” áp dụng khi bỏ key, không có nghĩa là có thể truyền `null`.
- ID phân biệt chữ hoa/thường. Regex của ID gói và ID kết nối **khác nhau**; xem đúng bảng của định dạng.
- Các file mẫu là mã Apache-2.0, có thể tải về và sửa để tạo gói của bạn.

## JSON Schema và mức bảo đảm

Tải các schema sinh trực tiếp từ model Core:

- [Bundle](../schemas/bizapp.schema.json)
- [Connection manifest](../schemas/connection.schema.json)
- [BPMN spec](../schemas/bpmn.schema.json)
- [JSON workflow](../schemas/json-workflow.schema.json)

Schema hỗ trợ editor/linter kiểm tra **cấu trúc**. Liên kết model–form–workflow, role, đồ thị, XML allowlist và quyền runtime còn được Core kiểm tra bằng code. Vì `workflows` trong Bundle là một map động, schema Bundle không tự áp schema JSON/BPMN cho từng phần tử; đọc đặc tả tương ứng và gọi API validate.

Trong CI, [`scripts/check_examples.py`](https://github.com/HouHackathon-CHP/opencity-documents/blob/dev/scripts/check_examples.py) nhập validator của commit Core đã ghim, kiểm tra ví dụ đúng/sai, phát hiện schema lệch và chạy luồng JSON tạo–duyệt–cách ly tenant bằng DB tạm. Đây không thay thế kiểm thử Keycloak/Gateway/Flowable trên stack thật.
