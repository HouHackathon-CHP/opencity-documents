<!-- SPDX-FileCopyrightText: 2026 HouHackathon-CHP
SPDX-License-Identifier: Apache-2.0 -->

# Kiến trúc DX-OS và hai cách mở rộng ứng dụng

DX-OS là nền tảng dịch vụ lõi headless. Ứng dụng chuyên ngành giữ logic và giao diện riêng; gói khai báo là một cách dùng core cho nghiệp vụ biểu mẫu–hồ sơ–quy trình. Không bắt buộc chuyển toàn bộ OpenCity thành manifest.

## Ranh giới theo đề thi

| Tầng | Trách nhiệm | Ánh xạ hiện tại |
| --- | --- | --- |
| 1 — Dịch vụ lõi | Identity, Gateway, dữ liệu/tệp, workflow, bộ thực thi gói; chỉ có API | `dxos-core`: Keycloak, FastAPI, PostgreSQL, SeaweedFS, ClamAV, Flowable |
| 2 — Năng lực H-P-D-I | Giao diện và năng lực dùng chung cho con người, quy trình, dữ liệu, AI | `/apps` là giao diện hồ sơ/quy trình dùng chung; AI hiện chủ yếu phục vụ OpenCity |
| 3 — Nghiệp vụ chuyên ngành | Quy tắc và trải nghiệm của từng lĩnh vực | OpenCity backend, các màn hình đô thị trên Web/Android |

Tầng là trách nhiệm kiến trúc, không phải thứ tự frontend → backend → database. Một repo frontend có thể chứa cả giao diện dùng chung ở Tầng 2 và màn hình chuyên ngành ở Tầng 3. Hệ thống chưa triển khai đầy đủ mọi năng lực H-P-D-I trong khung tham chiếu.

## Luồng kết nối hiện tại

```mermaid
flowchart TB
    ADMIN[Quản trị viên] -->|Cài gói khai báo| UI[Web /apps]
    USERS[Người dùng] --> UI
    USERS --> CITY[Web và Android OpenCity]
    UI -->|JWT /api/apps| GW[Gateway FastAPI]
    CITY -->|JWT /api/opencity| GW
    GW --> KC[Keycloak]
    GW --> APP[Bộ thực thi gói trong workflow service]
    GW --> BE[Backend OpenCity hoặc ứng dụng riêng]
    BE --> AI[AI chuyên biệt]
    BE --> DATA[Data API]
    BE --> WF[Workflow API /instances]
    APP --> PG[(PostgreSQL)]
    APP --> FLOW[Flowable BPMN]
    WF --> FLOW
    WF --> PG
    FLOW --> PG
    DATA --> PG
    DATA --> AV[ClamAV trước khi ghi tệp]
    AV --> S3[SeaweedFS]
```

## Hai cách thêm nghiệp vụ

- **Gói khai báo:** model, form, role và BPMN được cài theo tenant. Dùng `/apps` để tạo hồ sơ và xử lý task; không build lại core. Phù hợp xin nghỉ hoặc sửa thiết bị.
- **Ứng dụng có code riêng:** backend/frontend riêng dùng dịch vụ core. Đăng ký manifest `dxos.connection.v1` vào Registry động để Gateway phân giải backend theo tenant; `EXTRA_UPSTREAMS` còn là lựa chọn tương thích cũ. Phù hợp bản đồ, mô phỏng giao thông, thuật toán hoặc tích hợp bên ngoài.

Hai cách có thể phối hợp qua API và scope. Registry động đã có; SDK và connector gọi backend tùy ý từ BPMN chưa được triển khai. [Hướng dẫn tích hợp](application-integration.md) mô tả phần đã có và giới hạn.

## An toàn và tương thích

Gateway xác thực JWT rồi tự gắn `X-DXOS-*` và `X-Internal-Secret`. Service nội bộ không được công khai ra Internet. `/api/apps` cho phép client Web đã xác thực, còn JWT người dùng gọi `/api/data` và `/api/workflow` cần client `dxos-cli`. Backend kết nối dùng app credential giới hạn scope/tài nguyên qua Gateway và giữ kiểm tra quyền chuyên ngành.

ClamAV quét trước khi lưu tệp; scanner lỗi thì từ chối upload. Đây là quét theo cơ sở chữ ký, không bảo đảm phát hiện mọi mã độc. Phản ánh mới dùng Flowable qua API cũ; hồ sơ JSON cũ tiếp tục hoạt động. Core ghi audit theo chuỗi băm, có checkpoint ký Ed25519 và hỗ trợ xuất Parquet/truy vấn DuckDB. Cần lưu checkpoint bên ngoài để tăng khả năng phát hiện sửa lại toàn bộ chuỗi; đây không phải bảo đảm bất biến tuyệt đối trước quản trị viên DB.

Việc định tuyến thêm upstream không tự tạo role, schema, UI hay tích hợp nghiệp vụ. Tenant cách ly trong code hiện có; mỗi endpoint mới vẫn cần kiểm tra quyền và test cách ly.

Tra cứu mọi trường và ví dụ cài gói tại [Sổ tay lập trình Core](../developers/index.md).
