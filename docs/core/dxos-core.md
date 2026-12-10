<!-- SPDX-FileCopyrightText: 2026 HouHackathon-CHP
SPDX-License-Identifier: Apache-2.0 -->

# Lõi DX-OS Core

Core cung cấp API headless, còn giao diện `/apps` nằm trong repo frontend. [Kiến trúc](../architecture/overview.md) giải thích ba tầng và [tích hợp ứng dụng](../architecture/application-integration.md) hướng dẫn hai cách mở rộng.

| Thành phần | Hiện thực | Trách nhiệm |
| --- | --- | --- |
| Identity | Keycloak 26.4.0 | OIDC/PKCE, tài khoản, tenant, role |
| Gateway | FastAPI + PyJWT | JWT, CORS, định tuyến, header nội bộ; chưa thay bằng APISIX |
| Data | FastAPI + PostgreSQL | Bản ghi JSON và lịch sử theo tenant |
| Object store | SeaweedFS 4.48 | Tệp qua S3 trong mạng nội bộ |
| Scanner | ClamAV 1.4.7 | Quét INSTREAM trước lưu; lỗi scanner trả 503, phát hiện mã độc trả 422 |
| Workflow API và package runtime | FastAPI + PostgreSQL | API tương thích, phiên bản gói, hồ sơ, quyền và lịch sử |
| BPMN engine | Flowable 7.2.0 | Process, task, nhánh song song/quyết định, ủy quyền và timer |

## API và quyền

| Prefix qua Gateway | Mục đích |
| --- | --- |
| `/api/apps` | API gói/hồ sơ cho Web đã xác thực; kiểm tra role và tenant ở runtime |
| `/api/opencity` | Nghiệp vụ đô thị, kiểm tra cả phạm vi đơn vị ở backend |
| `/api/data`, `/api/workflow` | API tổng quát, Gateway yêu cầu client `dxos-cli` |

`POST /api/apps/packages/validate`, `POST /api/apps/packages` và disable yêu cầu admin trong tenant. `GET /packages` lọc model theo quyền; quyền đọc hồ sơ, tạo và thực hiện task được kiểm tra riêng. Không truyền quyền bằng header tự tạo từ trình duyệt.

## BPMN và API phản ánh cũ

Phản ánh mới dùng Flowable khi `WORKFLOW_REPORT_ENGINE=flowable` (Compose hiện tại). JSON workflow cũ tiếp tục xử lý các instance cũ. Core giữ các trạng thái `submitted → triaged → assigned → resolved`; trạng thái tiếp nhận/chuyển đơn vị của OpenCity nằm trong metadata nghiệp vụ backend, không phải toàn bộ đều là state trong core.

Backend truyền `due_at` lúc giao việc; phân công lại cập nhật timer. Khi timer leo thang, API giữ `assigned` và thêm `sla_escalated` để tương thích client cũ. Response có `workflow_engine`. Core và Flowable có transaction riêng: business key, Idempotency-Key và `/api/apps/reconcile` hỗ trợ đối soát, không phải distributed transaction.

## Quét tệp và vận hành

Backend kiểm tra ảnh và gọi `/objects/scan` trước khi tạo phản ánh có ảnh. Data service quét lại trước khi ghi SeaweedFS. Lỗi upload/storage/workflow sau khi đã tạo record vẫn có thể giữ hồ sơ với cảnh báo; preflight không biến toàn luồng thành transaction nguyên tử.

Nhật ký PostgreSQL chưa có hash-chain, không được gọi là sổ cái chống sửa. Các script backup/restore, smoke sự cố và đóng gói release nằm trong repo core; xem [vận hành](../operations/testing-cicd.md) và [README nguồn](https://github.com/HouHackathon-CHP/dxos-core#readme) để biết lệnh, phạm vi và giới hạn SBOM.

## Dành cho người tích hợp

[Sổ tay lập trình Core](../developers/index.md) có hướng dẫn từ A–Z, đặc tả từng trường của gói/kết nối, BPMN, API runtime và ví dụ tải về.
