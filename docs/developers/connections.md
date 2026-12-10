<!-- SPDX-FileCopyrightText: 2026 HouHackathon-CHP
     SPDX-License-Identifier: Apache-2.0 -->
# dxos.connection.v1: ứng dụng có backend riêng

Định dạng này đăng ký **route, tài nguyên và quyền gọi Core** cho backend của bạn. Nó không phải package form/workflow và không tự triển khai container. Nguồn: [`data/app/connections.py`](https://github.com/HouHackathon-CHP/dxos-core/blob/6320b96c3c6173ce0817eaa5da9f717f51df894c/data/app/connections.py), [`gateway/app/main.py`](https://github.com/HouHackathon-CHP/dxos-core/blob/6320b96c3c6173ce0817eaa5da9f717f51df894c/gateway/app/main.py).

## Các file và điều kiện triển khai

Chỉ **manifest JSON** là đầu vào Registry. Repo ứng dụng vẫn có mã backend/frontend, dependency và cấu hình container của riêng nó. Muốn Gateway dùng đăng ký động, vận hành Core với `CONNECTION_REGISTRY_ENABLED=true`. Backend phải cùng mạng mà Gateway truy cập được và có DNS/service alias **`{id}-backend`**; ví dụ `library-backend:8000`.

Không có trường tùy ý `backend_url`. Registry ghép đích `http://{id}-backend:{backend_port}`. `entrypoint` chỉ là đường dẫn giao diện/metadata, không đổi upstream. Phần này là trách nhiệm triển khai; validate không thử kết nối tới backend.

## Tất cả trường manifest

| Trường | Kiểu / giới hạn | Bắt buộc / mặc định |
| --- | --- | --- |
| `format` | Chính xác `dxos.connection.v1` | Có |
| `id` | Regex `^[a-z][a-z0-9-]{0,47}$`, 1–48 ký tự | Có; không dấu gạch dưới |
| `name` | String 1–120 ký tự | Có |
| `version` | `major.minor.patch`, mỗi số không có zero đầu trừ `0` | Có; không `v`, prerelease |
| `backend_port` | Integer 1–65535 | Không; 8000 |
| `entrypoint` | Regex `^/[A-Za-z0-9/_-]*$` | Không; `/` |
| `scopes` | Array string, tối đa 20, duy nhất, thuộc bảng bên dưới | Có; có thể rỗng |
| `record_kinds` | Array Resource, tối đa 50 | Không; `[]` |
| `workflow_keys` | Array Resource, tối đa 50 | Không; `[]` |
| `package_ids` | Array Resource, tối đa 50 | Không; `[]` |
| `delegation_roles` | Array Resource, tối đa 20 | Không; `[]` |
| `public_get` | Array đường dẫn tương đối, tối đa 100 | Không; `[]` |

Resource regex: `^[A-Za-z0-9_-]{1,128}$`; từng danh sách Resource không được trùng. ID dành riêng không dùng được: `data`, `workflow`, `apps`, `connections`, `connector`, `identity`, `gateway`, `audit`, `analytics`, `intelligence`.

### Ràng buộc chéo

- Có scope `records.*` hoặc `objects.*` → `record_kinds` không rỗng.
- Có `workflow.*` → `workflow_keys` không rỗng.
- Có `packages.*` hoặc `cases.*` → `package_ids` không rỗng.
- `delegation_roles` không rỗng → cần `identity.delegate`; không được chứa `admin` hoặc `public`.
- Tài nguyên record/workflow/package được ràng buộc duy nhất cho một connection trong mỗi tenant; chiếm tài nguyên của ứng dụng khác → 409.

## Ví dụ hoàn chỉnh

```json
--8<-- "examples/connection/manifest.json"
```

Tải [manifest](../examples/connection/manifest.json) và [JSON Schema](../schemas/connection.schema.json). Đây là hợp đồng kết nối cho một backend thư viện mà bạn cần tự triển khai, không phải ứng dụng thư viện dựng sẵn trong repo docs.

### public_get

`catalog` và `catalog/{id}` cho phép GET không token qua `/api/library/catalog` và `/api/library/catalog/book-1`. Không thêm `/` đầu đường dẫn. Regex đường dẫn: `[a-z0-9.-]+(?:/(?:[a-z0-9.-]+|\{id\}))*`; không có segment `.`/`..`. `{id}` khớp đúng một segment hợp lệ theo Gateway, không phải wildcard mọi chiều sâu.

GET công khai dùng tenant cấu hình `PUBLIC_TENANT` (mặc định `demo`), không tự biết tenant của người chưa đăng nhập. POST/PATCH không công khai theo danh sách này. Nếu gửi token sai/hết hạn, Gateway vẫn báo lỗi thay vì tự coi là anonymous. Backend phải chấp nhận và xử lý danh tính role `public` cho route đó.

## 13 scope và route thực tế

Các route dưới đây dùng **credential ứng dụng** `dxapp.*`. Scope chỉ cho phép đúng method/path trong bảng; không có wildcard quyền toàn hệ thống.

| Scope | Method / route Gateway |
| --- | --- |
| `records.read` | GET `/api/data/records`, `/records/{id}`, `/records/{id}/history` |
| `records.write` | POST `/api/data/records`; PATCH `/api/data/records/{id}` |
| `objects.read` | GET `/api/data/objects/{id}` |
| `objects.write` | POST `/api/data/objects` |
| `objects.scan` | POST `/api/data/objects/scan` |
| `workflow.read` | GET `/api/workflow/definitions`, `/instances`, `/instances/{id}` |
| `workflow.start` | POST `/api/workflow/instances` |
| `workflow.act` | POST `/api/workflow/instances/{id}/actions/{action}` |
| `packages.read` | GET `/api/workflow/apps/packages`, `/api/workflow/apps/packages/{id}/models/{model}/form` |
| `cases.read` | GET `/api/workflow/apps/cases`, `/api/workflow/apps/cases/{id}` |
| `cases.create` | POST `/api/workflow/apps/packages/{id}/models/{model}/cases` |
| `intelligence.classify` | POST `/api/intelligence/classify` |
| `identity.delegate` | Bổ trợ danh tính cho các route đã cấp; không phải endpoint quản trị user |

Các đoạn viết tắt trong ô cùng dòng kế thừa prefix `/api/data` hoặc `/api/workflow`. `dxapp.*` không truy cập `/api/apps`, `/api/identity` hoặc `/api/connections`, không cài gói, không PATCH case hay complete task BPMN qua cases API trong v1. Scope `workflow.act` thuộc API instance, không phải mọi action của gói. Role/ownership/resource checks của dịch vụ vẫn áp dụng sau kiểm tra scope.

## Đăng ký và cấp credential

Các lệnh PowerShell chạy từ repo docs, cần JWT người quản trị cùng tenant có realm role `admin`:

```powershell
$Gateway = 'http://localhost:8000'
$Headers = @{ Authorization = "Bearer $env:DXOS_TOKEN" }
$Manifest = Get-Content docs/examples/connection/manifest.json -Raw
Invoke-RestMethod -Method Post -Uri "$Gateway/api/connections/applications/validate" -Headers $Headers -ContentType 'application/json' -Body $Manifest
$Install = Invoke-RestMethod -Method Post -Uri "$Gateway/api/connections/applications" -Headers $Headers -ContentType 'application/json' -Body $Manifest
$Credential = Invoke-RestMethod -Method Post -Uri "$Gateway/api/connections/applications/library/credentials" -Headers $Headers -ContentType 'application/json' -Body '{"scopes":["records.read","records.write"]}'
$AppHeaders = @{ Authorization = "Bearer $($Credential.token)" }
Invoke-RestMethod -Method Post -Uri "$Gateway/api/data/records" -Headers $AppHeaders -ContentType 'application/json' -Body '{"kind":"library-book","payload":{"title":"Example book"}}'
```

Lần đăng ký mới trả `upstream_secret`: lưu vào cấu hình bí mật của backend để backend xác thực request Gateway. Các lần đọc/đăng ký lại không trả lại secret đó. Credential là secret **khác**, `dxapp.<id>.<random>`, dùng backend → Core; token chỉ trả một lần khi cấp, DB lưu digest. Không đưa cả hai lên frontend hoặc Git. Không in `$Credential` trong terminal chia sẻ.

| API `/api/connections/applications` | Tác dụng |
| --- | --- |
| GET | Danh sách connection của tenant |
| POST `/validate` | Kiểm tra manifest, không deploy |
| POST | Đăng ký mới (201), hoặc nâng manifest |
| POST `/{id}/disable`, `/{id}/enable` | Tắt/bật định tuyến và sử dụng credential |
| GET `/{id}/history` | Lịch sử install/upgrade/enable/disable/credential |
| POST `/{id}/credentials` | Body `scopes`: 1–20 scope, tập con manifest, connection đang bật |
| GET `/{id}/credentials` | Metadata, không trả token |
| POST `/{id}/credentials/{credential_id}/revoke` | Thu hồi credential |

Manifest thay đổi phải có version **lớn hơn** theo bộ ba số; cùng nội dung là idempotent. Upgrade không tự bật lại connection đã disable. Binding đã giữ không tự giải phóng chỉ vì bỏ khỏi manifest; không có API uninstall giải phóng trong v1. Credential bị thu hồi không dùng lại được.

## Danh tính người dùng và ứng dụng

Luồng vào: client gửi JWT → Gateway tìm Registry theo tenant → chuyển request tới `library-backend`, kèm ngữ cảnh và upstream secret. Backend phải kiểm tra secret, không tin `X-DXOS-*` từ request trực tiếp ngoài Gateway.

Luồng ra: backend gửi app credential → Core giới hạn scope và tài nguyên theo manifest. Không có delegation thì actor là `application:library`, role `citizen`. Nếu thực sự cần ghi thay người dùng, cấp thêm `identity.delegate` và danh sách role nghiệp vụ cho phép; backend đã xác thực người dùng mới gửi `X-DXOS-User` và `X-DXOS-Roles`. Gateway lấy tenant từ credential và cắt role theo allowlist. Cơ chế này tin cậy backend được cấp quyền; nó không tự kiểm chứng một JWT người dùng thứ hai.

`EXTRA_UPSTREAMS` vẫn tồn tại cho tương thích định tuyến cũ; Registry động đã có trong phiên bản này. Khi thêm connection theo Registry đúng cấu hình, không sửa mã route Gateway cho từng nghiệp vụ; vẫn phải triển khai service, OAuth client/origin và quyền cần thiết.
