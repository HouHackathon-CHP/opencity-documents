<!-- SPDX-FileCopyrightText: 2026 HouHackathon-CHP
     SPDX-License-Identifier: Apache-2.0 -->
# Hướng dẫn Đóng góp Dự án (OpenCity & DX-OS Documentation)

Xin chân thành cảm ơn sự quan tâm và đóng góp của bạn cho **OpenCity & DX-OS Documentation** (`HouHackathon-CHP`).
Chúng tôi luôn chào đón mọi hình thức đóng góp, bao gồm báo lỗi nội dung, cập nhật hướng dẫn kỹ thuật, bổ sung bản dịch song ngữ và gửi Pull Request.

## Thông báo Lỗi & Đề xuất Cải tiến

- Kiểm tra tab **Issues** để xác minh vấn đề chưa được báo cáo trước đó.
- Sử dụng tiêu đề cụ thể, rõ ràng theo đúng mảng tài liệu (`docs`, `en`, `ui`, `setup`, `architecture`, `core`, `modules`, ...).
- Cung cấp đầy đủ thông tin: đường dẫn trang bị lỗi, ảnh chụp màn hình (nếu liên quan giao diện) và nội dung đề xuất sửa đổi.

## Quy trình Pull Request

1. Fork repository này về tài khoản cá nhân.
2. Tạo nhánh làm việc mới từ `dev` (hoặc `main`): `git checkout -b docs/ten-thay-doi` hoặc `fix/ten-loi`.
3. Chia nhỏ commit theo từng thay đổi có ý nghĩa (khuyến khích chuẩn Conventional Commits để `git-cliff` phân loại tự động vào `CHANGELOG.md`).
4. Khi cập nhật tài liệu hướng dẫn, vui lòng giữ đồng bộ cả hai bản **Tiếng Việt (`docs/`)** và **Tiếng Anh (`docs/en/`)**.
5. Chạy kiểm tra build tĩnh trước khi mở Pull Request:
   - `.\.venv\Scripts\python.exe -m mkdocs build --strict` (Windows) hoặc `python -m mkdocs build --strict` (Linux/macOS)
6. Push lên fork cá nhân và tạo Pull Request kèm mô tả rõ các trang tài liệu hoặc giao diện bị ảnh hưởng.

## Kiểm chứng đặc tả Core

Hướng dẫn lập trình ghim Core 1.4.0 tại commit `6320b96c3c6173ce0817eaa5da9f717f51df894c`.
Đặt checkout `dxos-core` bên cạnh repo tài liệu (hoặc truyền `--core-source`), rồi chạy:

```powershell
python -m pip install -r requirements.txt -r requirements-contract.txt
python scripts/check_examples.py --core-source ../dxos-core
python -m mkdocs build --strict
```

Khi sửa file mẫu, chạy `check_examples.py --write` để ghép lại bundle và sinh schema, sau đó chạy lại chế độ kiểm tra bình thường.
Không chỉnh schema bằng tay. Khi nâng phiên bản Core, review thay đổi validator, cập nhật pin trong script và workflow `reference.yml`, rà soát cả VI/EN và kiểm thử lại.
CI kiểm tra dữ liệu mẫu/luồng JSON bằng DB tạm; không thay thế kiểm thử tích hợp Gateway, Keycloak và Flowable.

## Tiêu chuẩn Nội dung & Giấy phép

- Tài liệu tuân thủ giấy phép **Apache License 2.0** ([LICENSE](LICENSE)).
- Không đưa thông tin nhạy cảm, mật khẩu thật, hoặc token API (`WAQI_API_TOKEN`, `X-Internal-Secret`) vào ví dụ tài liệu.
- Không commit thư mục build `site/` hoặc môi trường ảo `.venv/`.

## Nguyên tắc Cộng đồng

- Tôn trọng mọi thành viên và tuân thủ [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).
- Giữ thái độ trao đổi xây dựng, minh bạch và chuyên nghiệp.

## Liên hệ Hỗ trợ

Khi cần hỗ trợ, bạn có thể tạo Issue mới trên repository hoặc liên hệ nhóm phát triển qua:
- **Email**: hotro@opencity.id.vn
