<!--
  SPDX-FileCopyrightText: 2026 HouHackathon-CHP
  SPDX-License-Identifier: Apache-2.0
-->

# Kiểm thử, Giấy phép & CI/CD

Mọi repository trong hệ sinh thái **OpenCity & DX-OS** đều được thiết lập kiểm thử tự động, kiểm toán giấy phép mã nguồn mở và tự động hóa nhật ký thay đổi.

---

## 1. Bộ Kiểm thử Tự động (Automated Testing)

=== "DX-OS Core (`dxos-core`)"

    ```bash
    cd dxos-core
    python -m pytest -q                       # Unit tests Gateway, Data, Workflow
    python scripts/check_direct_licenses.py   # Kiểm tra giấy phép thư viện Python
    python scripts/smoke.py                   # Smoke test end-to-end với Keycloak, PostgreSQL & S3
    ```

=== "OpenCity Backend (`opencity-backend`)"

    ```bash
    cd opencity-backend
    python -m pytest -q                       # Unit & contract tests cho các domain routes
    python scripts/check_direct_licenses.py   # Kiểm tra giấy phép Python
    python scripts/smoke_app.py               # Cấp phát 17 vai trò & kiểm thử luồng nghiệp vụ
    ```

=== "OpenCity AI (`opencity-ai`)"

    ```bash
    cd opencity-ai
    python -m pytest -q                       # Kiểm thử endpoint /health, /analyze & ASR
    python scripts/check_direct_licenses.py   # Đảm bảo toàn bộ model & package đạt chuẩn Apache-2.0 / BSD / MIT
    ```

=== "OpenCity Web (`opencity-frontend`)"

    ```bash
    cd opencity-frontend
    npm run check:catalog                     # Kiểm tra schema services/catalog.json
    npm run check:licenses                    # Kiểm tra giấy phép npm dependencies
    npm run build                             # TypeScript check + Vite production build
    ```

---

## 2. Quy trình CI/CD trên GitHub Actions

Mỗi repository đều tích hợp workflow trong `.github/workflows/`:
- **CI (`.github/workflows/ci.yml`)**: Chạy tự động khi push hoặc tạo Pull Request vào `dev` / `main` để kiểm tra unit tests, license audit, Docker Compose validation và build.
- **Tự động cập nhật `CHANGELOG.md` (`.github/workflows/changelog.yml`)**: Sử dụng `orhun/git-cliff-action@v4` và cấu hình `cliff.toml` chuẩn tiếng Việt. Khi có merge vào `main` hoặc gắn tag phiên bản mới (`1.0.0`, `1.0.1`...), hệ thống tự sinh lại `CHANGELOG.md` kèm link commit và tác giả.
- **Triển khai Tài liệu (`.github/workflows/docs.yml`)**: Tự động build `mkdocs` và publish trang tài liệu lên GitHub Pages.

---

## 3. Quy chuẩn Commit (`Conventional Commits`)

Để `git-cliff` phân loại chính xác vào `CHANGELOG.md`, các commit tuân thủ định dạng:

| Prefix | Nhóm trong `CHANGELOG.md` | Ví dụ |
| --- | --- | --- |
| `feat:` / `feat(scope):` | Đã thêm | `feat(reports): thêm bộ lọc SLA quá hạn` |
| `fix:` / `fix(scope):` | Đã sửa | `fix(gateway): chuẩn hóa fallback tenant demo` |
| `docs:` | Tài liệu | `docs: cập nhật hướng dẫn cài đặt Local Stack` |
| `refactor:` | Đã thay đổi | `refactor(ai): tách lớp schemas và services` |
| `perf:` | Hiệu năng | `perf(bus): tối ưu chỉ mục tìm tuyến OSM` |
| `test:` | Kiểm thử | `test(gateway): bổ sung test kiểm tra JWT azp` |
| `ci:` / `chore:` | CI/CD / Bảo trì | `ci: thêm workflow tự động cập nhật CHANGELOG` |

## Kiểm tra runtime và phục hồi

```powershell
# From dxos-core, with the isolated stack running:
python scripts/smoke_bpmn.py
python scripts/smoke_full_stack.py
python scripts/smoke_resilience.py
# From opencity-frontend, after the integrated smoke has seeded accounts:
npm test
npm run test:e2e
```

Cài Chromium của Playwright hoặc đặt `E2E_CHROME_PATH`. Các script tạo dữ liệu thử; resilience test khởi động lại Flowable/ClamAV trong project riêng. Không chạy vào production. CI core có unit, tích hợp core, BPMN gói và kiểm tra Compose; full-stack/browser và restore drill là các kiểm tra riêng, chưa phải tất cả đều là gate CI.

`scripts/backup.py` tạm dừng dịch vụ ghi rồi chụp ba database core, object storage và SQLite ứng dụng nếu có. `verify` kiểm checksum; restore yêu cầu project mới có hậu tố `-restore-drill`. `scripts/verify_restore.py` đối chiếu stack nguồn/khôi phục riêng. Đây là CLI diễn tập, chưa tự lập lịch production. `scripts/package_release.py` tạo archive nguồn, checksum và inventory dependency trực tiếp core/image; không tự publish release hoặc tạo SBOM đầy đủ phụ thuộc gián tiếp. Lệnh và phạm vi cụ thể ở [README core](https://github.com/HouHackathon-CHP/dxos-core#readme).
