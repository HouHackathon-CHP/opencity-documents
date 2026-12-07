<!-- SPDX-FileCopyrightText: 2026 HouHackathon-CHP
SPDX-License-Identifier: Apache-2.0 -->

# Thêm ứng dụng vào DX-OS

## Chọn cách phù hợp

| Nhu cầu | Cách triển khai |
| --- | --- |
| Form, hồ sơ, phân quyền, phê duyệt | Gói khai báo + giao diện `/apps` |
| Bản đồ, mô phỏng, tính phí, thuật toán hoặc database riêng | Backend/frontend riêng + API core |
| Cần cả hai | Giữ phần chuyên biệt riêng, tái sử dụng API hồ sơ/quy trình khi phù hợp; phải viết phần tích hợp |

Core quy định giao tiếp và kiểm tra quyền; không giới hạn toàn bộ chức năng của ứng dụng vào các trường manifest.

## Ví dụ gói sửa chữa thiết bị đã có

Nguồn ở `dxos-core/packages/equipment-repair-bpmn/`:

```text
equipment-repair-bpmn/
├── manifest.json    # format dxos.bizapp.v1, id/version, model và role
├── forms.json       # thiết bị và mô tả sự cố
├── workflows.json   # liên kết XML, quyền và hành động cho từng task
└── repair.bpmn      # phân công, duyệt song song, hội tụ và timer
```

Luồng mẫu: phân công → đánh giá kỹ thuật và an toàn song song → xử lý → hoàn tất. Timer mẫu 30 giây ở bước xử lý chuyển sang giám sát; đây là thời gian demo. Gói xin nghỉ ở `packages/leave-request-bpmn` minh họa duyệt/từ chối và cấm người lập tự duyệt.

Trong thư mục `dxos-core`, sau khi dựng [stack kiểm thử](../getting-started/local-setup.md#stack-kiem-thu-bpmn-va-apps):

```powershell
# DXOS_TOKEN là access token của quản trị viên tenant.
python scripts/packages.py --url http://localhost:18000/api/apps validate packages/equipment-repair-bpmn
python scripts/packages.py --url http://localhost:18000/api/apps install packages/equipment-repair-bpmn
python scripts/packages.py --url http://localhost:18000/api/apps list
```

CLI ghép nội dung `.bpmn` vào bundle trước khi gửi. Qua Web, admin mở `/apps`, chọn manifest, forms, workflows và tệp BPMN rồi **Kiểm tra gói → Cài đặt**. Role cần được tạo/gán trong Keycloak; cài manifest không tự cấp quyền cho tài khoản.

Người dùng tạo hồ sơ bằng `POST /api/apps/packages/{id}/models/{model}/cases` với body `{"payload": {...}}`. Core kiểm tra form, role và tenant rồi tạo process. `Idempotency-Key` giúp retry tạo cùng hồ sơ. Mỗi hồ sơ giữ phiên bản gói lúc tạo; thay nội dung phải tăng version. Disable chỉ chặn tạo mới, giữ hồ sơ đang xử lý. Chưa có gỡ/xóa toàn bộ gói và dữ liệu.

Form hiện hỗ trợ string, integer, number, boolean và lựa chọn chuỗi. Chưa có quan hệ bảng tùy ý, trình thiết kế trực quan, upload field trong generic form hay chạy code plugin. BPMN cho phép tập phần tử hạn chế (user task, gateway, timer); chặn script/service task và extension tùy ý. Backend chuyên biệt vẫn có thể dùng Data API để quản lý tệp.

## Ví dụ ứng dụng chuyên biệt: quản lý giao thông

Ứng dụng giữ backend xử lý mô phỏng, database và trang bản đồ riêng. Để kết nối:

1. Triển khai backend trong mạng nội bộ, cấu hình secret nội bộ, role và tenant trong Keycloak.
2. Bổ sung mapping vào `EXTRA_UPSTREAMS` của Gateway, giữ các mapping đang dùng; không dùng tên dành riêng `apps`, `data`, `workflow`.
3. Backend kiểm tra secret/context danh tính, quyền và tenant ở từng endpoint. Dùng API core khi cần dữ liệu, quét/lưu tệp hoặc quy trình.
4. Thêm route UI hoặc liên kết đã duyệt trong service catalog; build/deploy ứng dụng và áp dụng lại cấu hình Gateway.

Ví dụ mapping triển khai (backend vẫn cần được viết và triển khai riêng):

```yaml
EXTRA_UPSTREAMS: '{"opencity":"http://opencity-backend:8000","traffic":"http://traffic-backend:8000"}'
```

`/api/traffic/...` được chuyển đến backend traffic. Mapping không tự tạo tích hợp tự động giữa cảm biến và workflow. Registry động, SDK và connector sự kiện/service task là hướng phát triển, chưa có trong bản hiện tại. [Kiến trúc tổng thể](overview.md) phân định trách nhiệm ba tầng.
