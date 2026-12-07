<!-- SPDX-FileCopyrightText: 2026 HouHackathon-CHP
     SPDX-License-Identifier: Apache-2.0 -->

<!-- REUSE-IgnoreStart -->

<!--
  Copyright 2026 HouHackathon-CHP

  Licensed under the Apache License, Version 2.0 (the "License");
  you may not use this file except in compliance with the License.
  You may obtain a copy of the License at

      http://www.apache.org/licenses/LICENSE-2.0

  Unless required by applicable law or agreed to in writing, software
  distributed under the License is distributed on an "AS IS" BASIS,
  WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
  See the License for the specific language governing permissions and
  limitations under the License.
-->

# Đóng góp, Bảo mật & Liên hệ

Hệ sinh thái **OpenCity & DX-OS** được phát triển theo tinh thần mã nguồn mở (**Apache License 2.0**) và luôn chào đón sự đóng góp từ cộng đồng.

---

## 1. Thông tin Liên hệ Chính thức

| Kênh thông tin | Địa chỉ |
| --- | --- |
| **Cổng Web Chính thức** | [https://opencity.id.vn/](https://opencity.id.vn/) |
| **Email Hỗ trợ & Liên hệ** | [hotro@opencity.id.vn](mailto:hotro@opencity.id.vn) |
| **Tổ chức GitHub** | [https://github.com/HouHackathon-CHP](https://github.com/HouHackathon-CHP) |

---

## 2. Quy trình Đóng góp (Contributing)

1. **Fork & Tạo nhánh từ `dev`**:
   - Nhánh `dev` là nhánh tích hợp chính cho các tính năng và bản sửa lỗi mới; nhánh `main` luôn giữ trạng thái ổn định để phát hành.
   - Đặt tên nhánh rõ ràng: `feature/ten-tinh-nang` hoặc `fix/mo-ta-loi`.
2. **Tuân thủ Tiêu chuẩn Mã nguồn & Giấy phép**:
   - Thêm `# SPDX-License-Identifier: Apache-2.0` (hoặc `// SPDX-License-Identifier: Apache-2.0` với Kotlin/TypeScript) vào đầu các tệp mã nguồn mới.
   - Không thêm thư viện có giấy phép xung đột với Apache-2.0 (chạy script kiểm tra giấy phép trước khi gửi PR).
3. **Kiểm thử & Gửi Pull Request**:
   - Đảm bảo toàn bộ test pass tại local.
   - Viết commit theo chuẩn Conventional Commits và gửi PR về nhánh `dev`.

---

## 3. Chính sách Bảo mật (Security Policy)

Chúng tôi duy trì và cập nhật bảo mật cho các phiên bản phát hành chính thức (`1.0.x`).

Nếu bạn phát hiện lỗ hổng bảo mật (ví dụ: rò rỉ khóa `X-Internal-Secret`, vượt qua kiểm tra JWT/RBAC/tenant, lỗ hổng upload tệp, hoặc lỗ hổng từ thư viện phụ thuộc), vui lòng **không** mở Issue công khai mà hãy gửi báo cáo trực tiếp qua:

- **Email**: [hotro@opencity.id.vn](mailto:hotro@opencity.id.vn)

**Cam kết phản hồi:**
1. Xác nhận đã tiếp nhận báo cáo trong vòng **48 giờ**.
2. Đánh giá mức độ nghiêm trọng trong vòng **7 ngày**.
3. Triển khai bản vá cho các lỗ hổng được xác nhận trong vòng **14 ngày** (hoặc sớm hơn tùy mức độ).

---

## 4. Quy tắc Ứng xử (Code of Conduct)

Dự án áp dụng **Contributor Covenant v2.0**: mọi thành viên và người đóng góp cần giữ thái độ tôn trọng, văn minh, tiếp thu phản hồi mang tính xây dựng và không có hành vi quấy rối dưới mọi hình thức. Vi phạm có thể được báo cáo về [hotro@opencity.id.vn](mailto:hotro@opencity.id.vn).

---

## 5. Đội ngũ Phát triển (HouHackathon-CHP)

| Thành viên | Vai trò / GitHub |
| --- | --- |
| **Trương Ngọc Hiểu** | [@hieutnago](https://github.com/hieutnago) |
| **Trần Trọng Chiến** | [@blueMonkey23](https://github.com/blueMonkey23) |
| **Nguyễn Hà Phương** | [@ourstorycomic](https://github.com/ourstorycomic) |

<!-- REUSE-IgnoreEnd -->
