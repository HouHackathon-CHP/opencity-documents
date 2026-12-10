<!-- SPDX-FileCopyrightText: 2026 HouHackathon-CHP
     SPDX-License-Identifier: Apache-2.0 -->
# Đặc tả dxos.bizapp.v1

Đây là hợp đồng mà [`workflow/app/business.py`](https://github.com/HouHackathon-CHP/dxos-core/blob/6320b96c3c6173ce0817eaa5da9f717f51df894c/workflow/app/business.py) kiểm tra. Ví dụ hoàn chỉnh ở [bài đầu tiên](quickstart.md). Tham khảo [schema máy đọc](../schemas/bizapp.schema.json) và [giới hạn](troubleshooting.md).

## Kiểu cơ sở

| Tên dùng trong tài liệu | Quy tắc |
| --- | --- |
| `Identifier` | Chuỗi regex `^[a-z][a-z0-9_-]{0,63}$`: 1–64 ký tự, chữ thường đầu tiên; ví dụ `request`, `leave-request` |
| `Role` | Chuỗi regex `^[A-Za-z0-9_-]{1,64}$`; phải khớp tên role trong token |
| `Version` | Chuỗi regex `^[0-9]+\.[0-9]+\.[0-9]+$`, tối đa 64 ký tự; không có tiền tố `v` hay hậu tố prerelease |
| Map | Object JSON với key là định danh, không phải array |

Version gói không áp cùng quy tắc với connection: validator gói hiện cho phép số có zero đầu; nên dùng `1.0.0` thông thường. Quy tắc nâng cấp riêng ở [runtime](runtime-api.md).

## 1. Bundle gửi lên API

```json
{
  "manifest": { "...": "nội dung manifest.json" },
  "forms": { "...": "nội dung forms.json" },
  "workflows": { "...": "nội dung workflows.json sau khi nhúng XML" }
}
```

Đoạn trên minh họa bố cục, **không phải gói có thể cài**. Cả ba trường là bắt buộc; không có wrapper `package`, `files`, `tenant_id`. Bộ mẫu có [bundle thật](../examples/leave-json/bundle.json).

| Trường | Kiểu | Bắt buộc | Ý nghĩa |
| --- | --- | --- | --- |
| `manifest` | Manifest | Có | Định danh và các model |
| `forms` | Map `Identifier → Form` | Có | Chính xác một form cho mỗi model |
| `workflows` | Map `Identifier → Workflow` | Có | Chính xác các workflow mà model tham chiếu |

Gửi thừa thuộc tính ngoài ba trường → 422. JSON workflow và BPMN là hai nhánh hợp lệ của `Workflow`; không ghép trường của chúng vào cùng một object.

## 2. manifest.json

| Trường | Kiểu / giới hạn | Bắt buộc / mặc định |
| --- | --- | --- |
| `format` | Literal `"dxos.bizapp.v1"` | Có |
| `id` | `Identifier` | Có; định danh gói trong tenant |
| `version` | `Version` | Có |
| `name` | String dài 1–200 | Có; tên hiển thị |
| `models` | Map `Identifier → ModelSpec`, 1–50 phần tử | Có |

### ModelSpec: `manifest.models.<model>`

| Trường | Kiểu / giới hạn | Bắt buộc / mặc định | Tác dụng |
| --- | --- | --- | --- |
| `name` | String dài 1–200 | Có | Nhãn model |
| `workflow` | `Identifier` | Có | Key trong `workflows` |
| `create_roles` | Array `Role`, ít nhất 1 | Có | Được tạo hồ sơ |
| `read_roles` | Array `Role` | Không; `[]` | Được đọc hồ sơ người khác trong tenant |
| `edit_roles` | Array `Role` | Không; `[]` | Được sửa payload khi đã có quyền đọc |

Các danh sách role là điều kiện **OR**, không phải yêu cầu đủ mọi role. Chủ hồ sơ luôn đọc được hồ sơ của mình; `admin` cùng tenant có quyền đọc/tạo/sửa. Role tạo không tự cho phép đọc hồ sơ của mọi người. Role sửa cũng không tự cấp quyền tìm/đọc hồ sơ. Quyền bấm action còn phải qua policy workflow, kể cả `admin`.

## 3. forms.json

Map key phải **bằng chính xác** tập key của `manifest.models`: không thiếu form và không có form dư. Hai model có thể tham chiếu cùng một workflow nhưng mỗi model vẫn có form riêng.

| Vị trí | Kiểu | Quy tắc |
| --- | --- | --- |
| `forms.<model>` | Form | Chỉ có trường `fields` |
| `fields` | Map `Identifier → FieldSpec` | Bắt buộc, 1–100 trường |

### FieldSpec: `forms.<model>.fields.<field>`

| Trường | Kiểu / giới hạn | Bắt buộc / mặc định | Ý nghĩa |
| --- | --- | --- | --- |
| `type` | `string`, `integer`, `number`, `boolean` | Có | Kiểu giá trị JSON |
| `label` | String dài 1–200 | Có | Nhãn hiển thị |
| `required` | Boolean | Không; `true` | Key phải có trong payload |
| `choices` | Array string hoặc `null` | Không; `null` | Nếu có array: phải không rỗng và type phải là string |
| `max_length` | Integer 1–20000 | Không; `2000` | Độ dài chuỗi tối đa; không phải giá trị số tối đa |

```json
{
  "request": {
    "fields": {
      "subject": {"type":"string","label":"Tiêu đề","max_length":200},
      "priority": {"type":"string","label":"Mức độ","choices":["normal","urgent"]},
      "quantity": {"type":"integer","label":"Số lượng"},
      "estimated_cost": {"type":"number","label":"Chi phí dự kiến"},
      "confirmed": {"type":"boolean","label":"Xác nhận"},
      "note": {"type":"string","label":"Ghi chú","required":false}
    }
  }
}
```

### Giá trị khi tạo/sửa hồ sơ

| Khai báo | Hợp lệ | Không hợp lệ |
| --- | --- | --- |
| `integer` | `2`, `0`, `-1` | `"2"`, `2.5`, `true`, `null` |
| `number` | `2`, `2.5`, `-1.2` hữu hạn | `"2.5"`, `true`, NaN/Infinity |
| `boolean` | `true`, `false` | `1`, `"true"`, `null` |
| String bắt buộc | `"abc"` trong giới hạn | `""`, `"   "`, dài quá max |
| String không bắt buộc | Bỏ key, `""`, string trong giới hạn | `null`, sai type, dài quá max |
| `choices` | Một string đúng trong danh sách | Giá trị khác; phân biệt hoa/thường |

Core không ép kiểu, không tự trim string trước khi lưu và không nhận key ngoài form. `required:false` cho phép **bỏ key**, không cho phép `null`. Boolean bắt buộc vẫn nhận `false`. Giá trị số âm/0 hiện không bị chặn bởi form; chưa có `minimum`, `maximum`, `pattern`, `date`, `array`, `object`, quan hệ hoặc upload field trong v1. Đừng thêm các trường ấy vào schema và kỳ vọng có validation.

## 4. workflows.json: nhánh JSON

Map workflow phải **bằng chính xác** tập `manifest.models.*.workflow`. Mỗi workflow có:

| Trường | Kiểu / giới hạn | Bắt buộc |
| --- | --- | --- |
| `key` | String không rỗng; bằng key map workflow | Có |
| `name` | String | Có |
| `initial_state` | `Identifier`, có trong `states` | Có |
| `states` | Array `Identifier`, ít nhất 1, không trùng | Có |
| `transitions` | Array Transition, có thể rỗng | Có |

Không đặt `engine:"json"`: engine JSON được chọn khi không có `engine:"flowable"`; trường `engine` khác cũng bị từ chối. Key workflow tự nó đã chịu regex Identifier của map.

### Transition

| Trường | Kiểu / quy tắc | Bắt buộc / mặc định |
| --- | --- | --- |
| `action` | `Identifier` | Có |
| `from_state` | `Identifier` thuộc `states` | Có |
| `to_state` | `Identifier` thuộc `states` | Có |
| `roles` | Array `Role`, ít nhất 1 | Có |
| `different_from_starter` | Boolean | Không; `false` |

Mỗi cặp `(from_state, action)` duy nhất: không thể có hai đích khác nhau cho cùng một thao tác từ cùng trạng thái. Cùng action có thể xuất hiện ở các trạng thái khác nhau. State không có transition đi ra được coi là hoàn tất. Validator không chứng minh mọi state đều đến được hoặc đồ thị không có vòng lặp; tác giả phải kiểm thử nghiệp vụ.

```json
{
  "leave": {
    "key":"leave", "name":"Leave approval", "initial_state":"submitted",
    "states":["submitted","approved","rejected"],
    "transitions":[
      {"action":"approve","from_state":"submitted","to_state":"approved","roles":["leave_approver"],"different_from_starter":true},
      {"action":"reject","from_state":"submitted","to_state":"rejected","roles":["leave_approver"],"different_from_starter":true}
    ]
  }
}
```

## 5. Nhánh Flowable và đóng gói

Nếu cần BPMN, thay object workflow bằng `engine`, `xml`, `tasks`, được mô tả ở [đặc tả BPMN](bpmn-reference.md). Trên đĩa dùng `xml_file` và file `.bpmn`; loader sẽ chuyển thành `xml` trước khi gọi API. Một gói có thể chứa nhiều workflow, mỗi workflow chọn một engine riêng.

Tệp khai báo mô tả **schema payload và policy**, không phải ORM migration: Core lưu case ở `biz_cases`, revision ở `biz_revisions`, cài đặt ở `biz_installations` và event ở `biz_events`. Không tự sinh bảng `request` từ tên model. Nếu nghiệp vụ cần ràng buộc/transaction/phép tính ngoài khả năng v1, dùng [backend riêng](connections.md).
