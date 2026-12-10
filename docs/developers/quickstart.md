<!-- SPDX-FileCopyrightText: 2026 HouHackathon-CHP
     SPDX-License-Identifier: Apache-2.0 -->
# Bài đầu tiên: tạo gói xin nghỉ

Mục tiêu: người có role `citizen` tạo đơn; người khác có role `leave_approver` duyệt; Core lưu payload và lịch sử. Dùng JSON workflow để học định dạng trước, chưa cần XML.

## 1. Chuẩn bị

Khởi chạy Core theo [hướng dẫn local](../getting-started/local-setup.md). Gateway mặc định `http://localhost:8000`; realm Keycloak `http://localhost:8081/realms/dxos`. Các lệnh dưới đây chạy trong **PowerShell**, ở thư mục repo `opencity-documents`; repo `dxos-core` nằm bên cạnh.

Cần ba tài khoản **cùng tenant**: người cài có realm role `admin`, người lập có `citizen`, người duyệt có `leave_approver`. Tạo role/tài khoản và cấu hình claim `tenant_id` trong Identity trước; bundle không làm bước này. Đừng dùng tài khoản quản trị realm `master` thay tài khoản realm `dxos`.

## 2. Viết ba tệp

```text
leave-json/
├── manifest.json     # Định danh, model và quyền
├── forms.json        # Các trường payload
└── workflows.json    # Trạng thái và thao tác
```

### manifest.json

```json
--8<-- "examples/leave-json/manifest.json"
```

### forms.json

```json
--8<-- "examples/leave-json/forms.json"
```

### workflows.json

```json
--8<-- "examples/leave-json/workflows.json"
```

`request` xuất hiện ở cả `manifest.models` và `forms`; `leave` nối `models.request.workflow` với `workflows.leave.key`. Cờ `different_from_starter` buộc người duyệt khác người tạo dù một người có cả hai role.

Tải [manifest](../examples/leave-json/manifest.json), [form](../examples/leave-json/forms.json), [workflow](../examples/leave-json/workflows.json), hoặc [bundle đã ghép](../examples/leave-json/bundle.json).

## 3. Lấy access token của người cài

Web/mobile dùng Authorization Code + PKCE. Trong môi trường local mẫu, client `dxos-cli` có Direct Access Grant để kiểm thử bằng terminal; nếu môi trường của bạn tắt grant này, lấy **access token** bằng luồng OIDC được quản trị viên cho phép. Không dùng ID token, refresh token hoặc mật khẩu làm Bearer token.

```powershell
$Gateway = 'http://localhost:8000'
$Realm = 'http://localhost:8081/realms/dxos'
function Get-DemoToken {
    param([string]$Username)
    $credentials = Get-Credential -UserName $Username -Message 'Tài khoản demo realm dxos'
    (Invoke-RestMethod -Method Post -Uri "$Realm/protocol/openid-connect/token" -Body @{
        grant_type = 'password'
        client_id = 'dxos-cli'
        username = $credentials.UserName
        password = $credentials.GetNetworkCredential().Password
    }).access_token
}
$env:DXOS_TOKEN = Get-DemoToken -Username 'YOUR_TENANT_ADMIN'
```

Không lưu token vào Git. Khi hết hạn, đăng nhập lấy token mới. Trên server thay cả Gateway và Realm bằng URL HTTPS đúng môi trường.

## 4. Kiểm tra và cài đặt

```powershell
python ../dxos-core/scripts/packages.py --url "$Gateway/api/apps" validate docs/examples/leave-json
python ../dxos-core/scripts/packages.py --url "$Gateway/api/apps" install docs/examples/leave-json
python ../dxos-core/scripts/packages.py --url "$Gateway/api/apps" list
```

Validate trả `{"valid":true,"id":"leave-request","version":"1.0.0"}`. Install trả HTTP **201**, có `enabled: true`. Validate chưa ghi cài đặt, chưa chứng minh engine đang hoạt động. CLI chỉ dùng thư viện chuẩn Python; validator offline ở cuối bài có phụ thuộc riêng.

Nếu dùng JSON bundle trực tiếp thay CLI:

```powershell
$AdminHeaders = @{ Authorization = "Bearer $env:DXOS_TOKEN" }
$Bundle = Get-Content docs/examples/leave-json/bundle.json -Raw
Invoke-RestMethod -Method Post -Uri "$Gateway/api/apps/packages/validate" -Headers $AdminHeaders -ContentType 'application/json' -Body $Bundle
Invoke-RestMethod -Method Post -Uri "$Gateway/api/apps/packages" -Headers $AdminHeaders -ContentType 'application/json' -Body $Bundle
```

## 5. Tạo hồ sơ bằng người lập

```powershell
$RequesterToken = Get-DemoToken -Username 'YOUR_REQUESTER'
$RequesterHeaders = @{ Authorization = "Bearer $RequesterToken" }
Invoke-RestMethod -Uri "$Gateway/api/apps/packages/leave-request/models/request/form" -Headers $RequesterHeaders
$CreateHeaders = @{ Authorization = "Bearer $RequesterToken"; 'Idempotency-Key' = 'leave-demo-001' }
$Body = Get-Content docs/examples/leave-json/create-case.json -Raw
$Case = Invoke-RestMethod -Method Post -Uri "$Gateway/api/apps/packages/leave-request/models/request/cases" -Headers $CreateHeaders -ContentType 'application/json' -Body $Body
$CaseId = $Case.id
$Case
```

Request body:

```json
--8<-- "examples/leave-json/create-case.json"
```

HTTP **201** trả hồ sơ có `id`, `package`, `version`, `model`, `owner`, `payload`, `state: "submitted"`, `created_at`. Lưu `id` từ response; không tự đặt ID hồ sơ trong payload. Gửi lại cùng idempotency key và payload sẽ lấy lại hồ sơ đó, không tạo đơn thứ hai. Đổi payload nhưng giữ key → **409**.

## 6. Duyệt và xem lịch sử

```powershell
$ApproverToken = Get-DemoToken -Username 'YOUR_APPROVER'
$ApproverHeaders = @{ Authorization = "Bearer $ApproverToken" }
$Detail = Invoke-RestMethod -Uri "$Gateway/api/apps/cases/$CaseId" -Headers $ApproverHeaders
$Detail.workflow.tasks
Invoke-RestMethod -Method Post -Uri "$Gateway/api/apps/cases/$CaseId/actions/approve" -Headers $ApproverHeaders
(Invoke-RestMethod -Uri "$Gateway/api/apps/cases/$CaseId" -Headers $RequesterHeaders).history
```

Người duyệt thấy `allowed_actions: ["approve","reject"]`; sau duyệt state là `approved`. Người lập gọi `approve` bị **403**; người tenant khác đọc cùng ID bị **404**. Dùng key mới khi tạo đơn tiếp theo.

## 7. Tắt, bật lại và sửa gói

```powershell
python ../dxos-core/scripts/packages.py --url "$Gateway/api/apps" disable leave-request
python ../dxos-core/scripts/packages.py --url "$Gateway/api/apps" install docs/examples/leave-json
```

Tắt gói chặn tạo hồ sơ mới, giữ hồ sơ cũ. Cài lại nội dung cùng version bật lại gói. Khi đổi form/quyền/workflow, tăng version trước khi cài. Hồ sơ cũ vẫn ghim schema và workflow cũ; không tự migrate. Xem [vòng đời và API](runtime-api.md).

## 8. Kiểm tra ví dụ mà không chạy dịch vụ

Từ một checkout Core đúng commit ghi ở [trang đầu](index.md):

```powershell
python -m pip install -r requirements-contract.txt
python scripts/check_examples.py --core-source ../dxos-core
```

Script dùng DB tạm và validator thật của Core, không truy cập server hay đọc `.env`. Kiểm thử full stack vẫn cần thực hiện các bước 3–7 trên hệ thống của bạn. Tiếp theo: [tra cứu từng trường](package-reference.md) hoặc [đổi sang BPMN](bpmn-reference.md).
