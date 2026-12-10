<!-- SPDX-FileCopyrightText: 2026 HouHackathon-CHP
     SPDX-License-Identifier: Apache-2.0 -->
# Đặc tả BPMN được hỗ trợ

Core dùng **một tập con BPMN** chạy qua Flowable. File xuất từ một modeler bất kỳ có thể chứa extension, BPMNDI hay service task không được phép. Đặc tả này bám [`workflow/app/bpmn.py`](https://github.com/HouHackathon-CHP/dxos-core/blob/6320b96c3c6173ce0817eaa5da9f717f51df894c/workflow/app/bpmn.py), không tuyên bố hỗ trợ toàn bộ BPMN 2.0.

## Các file cần có

```text
leave-bpmn/
├── manifest.json
├── forms.json
├── workflows.json
└── leave.bpmn
```

Ba file JSON có tên cố định khi dùng `scripts/packages.py`; tên `.bpmn` do bạn chọn, có thể nhiều file nếu nhiều workflow. Trong `workflows.json` trên đĩa:

```json
--8<-- "examples/leave-bpmn/workflows.json"
```

Loader chấp nhận `xml_file` trỏ tới `.bpmn` **nằm trong thư mục gói**, đọc UTF-8, xóa `xml_file`, thêm `xml` là nội dung XML. API không đọc ổ đĩa máy bạn và không nhận `xml_file`. Tải [bundle đã nhúng](../examples/leave-bpmn/bundle.json).

## Object workflow gửi API

| Trường | Kiểu / giới hạn | Bắt buộc |
| --- | --- | --- |
| `engine` | String chính xác `flowable` | Có |
| `xml` | String 1–200000 ký tự | Có; CRLF/CR được chuẩn hóa thành LF |
| `tasks` | Map `task ID → TaskPolicy`, 1–100 phần tử | Có |

Không thêm `key`, `states`, `transitions` của JSON workflow vào object này. Tham khảo [JSON Schema](../schemas/bpmn.schema.json).

### TaskPolicy

| Trường | Kiểu / quy tắc | Bắt buộc / mặc định |
| --- | --- | --- |
| `state` | Identifier `^[a-z][a-z0-9_-]{0,63}$` | Có; trạng thái khi task đang hoạt động |
| `roles` | Array role regex `^[A-Za-z0-9_-]{1,64}$`, ít nhất 1 | Có |
| `actions` | Map `action → outcome`, ít nhất 1 | Có; cả key và value là Identifier |
| `different_from_starter` | Boolean | Không; `false` |

Tập key của `tasks` phải **trùng chính xác** tập `id` của mọi `<userTask>` trực tiếp trong process. Không được quên policy hoặc khai báo task không có trong XML. Khi xử lý còn kiểm tra quyền đọc hồ sơ và assignee của task.

Ví dụ `"actions":{"approve":"approved"}`: gọi URL `/actions/approve`; Core ghi biến `decision="approve"`, `dxos_state="approved"`. Điều kiện XML dùng **action** `approve`, không dùng outcome `approved`.

## Ví dụ XML hoàn chỉnh

```xml
--8<-- "examples/leave-bpmn/leave.bpmn"
```

Tải [XML](../examples/leave-bpmn/leave.bpmn), [manifest](../examples/leave-bpmn/manifest.json), [form](../examples/leave-bpmn/forms.json). Cài bằng cùng CLI của [bài đầu tiên](quickstart.md), thay đường dẫn thành `docs/examples/leave-bpmn` và ID API thành `leave-request-bpmn`.

## Ngữ pháp XML

Namespace bắt buộc: `http://www.omg.org/spec/BPMN/20100524/MODEL`. Root là `definitions`, chứa **đúng một** process; process có đúng một `startEvent` trực tiếp và ít nhất một `endEvent` trực tiếp.

| Nhóm | Element được phép |
| --- | --- |
| Khung | `definitions`, `process`, `documentation` |
| Luồng | `startEvent`, `endEvent`, `userTask`, `sequenceFlow`, `incoming`, `outgoing` |
| Cổng | `exclusiveGateway`, `parallelGateway` |
| Chờ / thời gian | `boundaryEvent`, `intermediateCatchEvent`, `timerEventDefinition`, `timeDuration`, `timeDate` |
| Điều kiện | `conditionExpression` |

Attribute được phép: `id`, `name`, `targetNamespace`, `isExecutable`, `sourceRef`, `targetRef`, `default`, `attachedToRef`, `cancelActivity`, `gatewayDirection`, `type`. Attribute có namespace bị chặn, ngoại trừ `xsi:type`. Biểu thức `${...}` hoặc `#{...}` trong attribute bị chặn.

ID có mặt phải duy nhất trên toàn XML và khớp Identifier. `sequenceFlow.sourceRef/targetRef` phải tham chiếu node đã khai báo. `boundaryEvent.attachedToRef` phải là một user task. Đặt `isExecutable="true"` cho process thực thi.

### Rẽ nhánh

Chỉ chấp nhận đúng dạng:

```xml
<conditionExpression>${decision == 'approve'}</conditionExpression>
```

Tên trong dấu nháy phải là action đã khai báo trong một task policy. Không dùng `>=`, `&&`, `${payload.amount > 100}`, JavaScript hoặc expression tùy ý. Payload hồ sơ không tự được đưa thành các biến BPMN. Dùng exclusive gateway và `default="id_cua_sequence_flow"` cho nhánh mặc định nếu cần; policy và XML phải thống nhất.

### Timer

```xml
<boundaryEvent id="late" attachedToRef="approval" cancelActivity="true">
  <timerEventDefinition><timeDuration>PT48H</timeDuration></timerEventDefinition>
</boundaryEvent>
```

`timeDuration` nhận hằng số ISO-8601 với số nguyên dương cho ngày/giờ/phút/giây: `P1D`, `PT48H`, `PT30M`, `P1DT2H`. Không nhận `PT0S`, `P`, `PT`, số thập phân, tháng hoặc năm. `timeDate` có ngoại lệ biểu thức `${dxos_due}`; runtime gói tổng quát hiện không cung cấp trường API để người dùng đặt biến này. Với gói mới, dùng duration hằng số hoặc ngày tuyệt đối được Flowable chấp nhận; thử deployment trên engine thật trước khi dùng.

### Song song và trạng thái

`parallelGateway` cho phép nhiều task cùng hoạt động. Khi có một task, `state` của case là policy state của task đó; nhiều task → `parallel`; chưa có task nhưng process chưa kết thúc → `waiting`. Khi kết thúc, snapshot dùng biến `dxos_state` (mặc định fallback `completed` khi không có biến), không tự suy state từ tên end event. UI phải đọc `bpmn.tasks` và `bpmn.completed`, không chỉ nhìn một chuỗi state.

Nếu action khớp nhiều task hoạt động, gọi `/actions/{action}?task_id={runtime-task-id}`. `task_id` lấy từ response, **không** phải XML ID như `approval`.

## Những thứ bị chặn và cần kiểm thử thêm

- DTD, entity, namespace lạ, `extensionElements`, `flowable:*`, listener, script/service task, subprocess, call activity, BPMNDI bị từ chối.
- Validate kiểm tra allowlist và một số liên kết; nó không chứng minh deadlock-free, mọi đường đi đều kết thúc, mọi loại attribute đều có ý nghĩa hợp lệ với Flowable.
- `POST /packages/validate` chưa deploy. `POST /packages` cần Flowable khả dụng; engine có thể từ chối XML dù đã qua kiểm tra allowlist.
- Để gọi dịch vụ ngoài hoặc tính toán nghiệp vụ tùy ý, xây backend riêng theo [connection](connections.md); không nhét script vào XML.
