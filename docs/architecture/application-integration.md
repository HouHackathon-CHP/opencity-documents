<!-- SPDX-FileCopyrightText: 2026 HouHackathon-CHP
     SPDX-License-Identifier: Apache-2.0 -->
# Tích hợp ứng dụng vào DX-OS

Core có hai hợp đồng mở rộng qua API, tách khỏi giao diện. Xem **[Sổ tay lập trình DX-OS Core](../developers/index.md)** để viết tệp, tra cứu mọi trường và chạy ví dụ từ đầu.

| Nhu cầu | Cách kết nối | Tài liệu |
| --- | --- | --- |
| Form, hồ sơ, role, phê duyệt | Gói `dxos.bizapp.v1`, runtime Core thực thi | [Bài đầu tiên](../developers/quickstart.md), [đặc tả gói](../developers/package-reference.md) |
| Gateway, song song, timer | Gói khai báo + BPMN qua Flowable | [Đặc tả BPMN](../developers/bpmn-reference.md) |
| Bản đồ, mô phỏng, phép tính, database chuyên biệt | Backend riêng đăng ký `dxos.connection.v1` vào Registry | [Connection](../developers/connections.md) |
| Cần cả hai | Backend kết nối gọi scope hồ sơ/gói được cấp | [API và vòng đời](../developers/runtime-api.md) |

## Một gói khai báo đi qua những bước nào?

1. Viết `manifest.json`, `forms.json`, `workflows.json`; thêm `.bpmn` nếu dùng Flowable.
2. Loader ghép bundle và nhúng XML; kiểm tra bằng `POST /api/apps/packages/validate`.
3. Admin cùng tenant cài bằng `POST /api/apps/packages`.
4. Client lấy form, tạo case và xử lý action theo role. Core kiểm schema, tenant và workflow policy.
5. Case ghim revision; disable chặn tạo mới và giữ dữ liệu/lịch sử cũ.

Core headless không yêu cầu màn hình cài đặt của OpenCity. CLI, UI riêng như ProcureFlow hoặc công cụ quản trị đều có thể gọi cùng API. Cài gói không tự sinh website và không tự cấp role/tài khoản Keycloak. [ProcureFlow](../developers/procureflow.md) giải thích bốn file thực tế và phần giao diện riêng.

## Backend riêng được kết nối thế nào?

Registry động **đã có** trong Core 1.4.0. Bật `CONNECTION_REGISTRY_ENABLED`, triển khai backend với DNS `{id}-backend`, đăng ký manifest và cấp credential có scope. Gateway phân giải route `/api/{id}/...` theo tenant mà không cần thêm route nghiệp vụ vào mã nguồn Core.

Backend kiểm tra upstream secret khi nhận request Gateway, và dùng credential riêng khi gọi Data/Workflow/AI Core. `EXTRA_UPSTREAMS` còn là cấu hình tương thích cũ, không phải cách duy nhất thêm ứng dụng. Đăng ký không tự deploy container, cấu hình origin OIDC hay viết logic nghiệp vụ.

Giới hạn form/BPMN và API được ghi rõ trong [sổ tay](../developers/index.md) và [bảng lỗi](../developers/troubleshooting.md).
