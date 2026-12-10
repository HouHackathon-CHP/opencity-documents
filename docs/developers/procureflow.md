<!-- SPDX-FileCopyrightText: 2026 HouHackathon-CHP
     SPDX-License-Identifier: Apache-2.0 -->
# Đọc gói ProcureFlow từ đầu đến cuối

Ví dụ mua sắm độc lập ở [`dxos-core/examples/procureflow`](https://github.com/HouHackathon-CHP/dxos-core/tree/6320b96c3c6173ce0817eaa5da9f717f51df894c/examples/procureflow). Nó không cần backend OpenCity. Thư mục `package/` khai báo nghiệp vụ; `web/` là giao diện riêng gọi API Core; `scripts/` hỗ trợ đóng gói, tài khoản demo và kiểm thử. **Bundle không chứa toàn bộ UI.**

## Bốn file và liên kết

| File | Khai báo | Liên kết phải khớp |
| --- | --- | --- |
| [manifest.json](../examples/procurement/manifest.json) | Package `procurement`, model `request`, quyền tạo/đọc/sửa | `request.workflow = purchase` |
| [forms.json](../examples/procurement/forms.json) | `item`, `department`, `quantity`, `budget_band`, `reason`, `supplier`, `delivery_notes` | Form key `request` bằng model key |
| [workflows.json](../examples/procurement/workflows.json) | Engine Flowable, XML file và 5 task policies | Workflow key `purchase`; `xml_file=purchase.bpmn` |
| [purchase.bpmn](../examples/procurement/purchase.bpmn) | Luồng thực thi và timer | User task IDs trùng keys trong `tasks` |

### manifest.json

```json
--8<-- "examples/procurement/manifest.json"
```

### forms.json

```json
--8<-- "examples/procurement/forms.json"
```

`quantity` là string có `choices`, không phải integer; UI phải gửi `"2"` trong gói này. `supplier` và `delivery_notes` tùy chọn nên người lập có thể bỏ key. Buyer có edit role để bổ sung sau; khi PATCH vẫn gửi lại toàn bộ required fields.

### workflows.json

```json
--8<-- "examples/procurement/workflows.json"
```

### Luồng và người xử lý

```mermaid
flowchart LR
    A[Requester tạo đề nghị] --> B[Finance kiểm tra ngân sách]
    B -->|budget_approve| C[Approver phê duyệt]
    B -->|budget_reject| R[Từ chối]
    C -->|approve| D[Buyer mua hàng]
    C -->|reject| R
    D -->|purchase| E[Approver nghiệm thu]
    D -->|48 giờ| F[Approver xử lý quá hạn]
    E -->|accept| G[Hoàn tất]
    F -->|close_overdue| G
    F -->|cancel| H[Hủy]
```

Quyền lần lượt: `purchase_requester`, `purchase_finance`, `purchase_approver`, `purchase_buyer`. Mọi task bật chống người tạo tự xử lý. XML dùng `budget_approve` và `approve` làm điều kiện rẽ nhánh, không dùng outcome `budget_approved`/`approved`. Timer gắn vào task mua hàng dùng `PT48H`; không chờ 48 giờ để demo nhánh chính.

## Đóng gói và cài

Tại thư mục Core:

```powershell
python examples/procureflow/scripts/build_bundle.py
python scripts/packages.py validate examples/procureflow/package
python scripts/packages.py install examples/procureflow/package
```

`build_bundle.py` tạo `examples/procureflow/web/public/procurement.bundle.json`, thay `xml_file` bằng `xml`. Đặt `DXOS_TOKEN` của admin đúng tenant trước lệnh CLI. Có thể gửi file bundle đó bằng `POST /api/apps/packages`; upload UI là một client của cùng API, không phải cơ chế cài khác.

Repo docs có [bundle tương đương tải sẵn](../examples/procurement/bundle.json), được CI đối chiếu với bốn tệp mẫu. Mỗi lần đổi XML/form/manifest, đóng gói lại và tăng version trước khi cài vào tenant đã có revision cũ.

## Chạy UI và kiểm thử

Làm theo README của example để setup tài khoản **ở local**, cài gói và chạy `npm ci`, `npm run dev`. Lệnh setup tạo/cập nhật tài khoản demo qua Keycloak nên không chạy tùy tiện trên production. Portal cần redirect URI, web origin và CORS tương ứng; backend Core vẫn headless.

Kiểm thử: tạo đề nghị → finance thông qua → approver duyệt → buyer PATCH nhà cung cấp và xác nhận mua → approver nghiệm thu → xem history. Kiểm tra thêm từ chối, người tạo tự duyệt bị chặn, tenant khác không đọc được và disable không xóa hồ sơ cũ. Các bước vận hành chi tiết ở [runtime API](runtime-api.md).

## Khi ví dụ không đủ

Gói v1 không tự tính thuế, cộng dòng hàng, quản lý tồn kho hoặc gọi hệ thống thanh toán. `budget_band` là lựa chọn khai báo, không phải sổ kế toán. Những khả năng đó cần dịch vụ nghiệp vụ/backend riêng; vẫn dùng được Identity, Data, Objects, Audit và Workflow của Core theo [connection](connections.md).
