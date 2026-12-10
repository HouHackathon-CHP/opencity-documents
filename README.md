<!-- SPDX-FileCopyrightText: 2026 HouHackathon-CHP
     SPDX-License-Identifier: Apache-2.0 -->
<div align="center">

<img src="docs/assets/brand/logo-3d.png" alt="OpenCity" width="140">

# OpenCity & DX-OS Documentation

**Cổng Tài liệu Kỹ thuật Chính thức của Hệ sinh thái Chuyển đổi số Đô thị Mở (DX-OS & OpenCity)**

<p>
  <a href="#gioi-thieu">Giới thiệu</a> &bull;
  <a href="#noi-dung">Nội dung Tài liệu</a> &bull;
  <a href="#cong-nghe">Công nghệ</a> &bull;
  <a href="#cau-truc">Cấu trúc Dự án</a> &bull;
  <a href="#cai-dat">Cài đặt &amp; Chạy Local</a> &bull;
  <a href="#thanh-vien">Đội ngũ</a>
</p>

<p>
  <img src="https://img.shields.io/badge/License-Apache_2.0-0f172a?style=flat-square" alt="License">
  <img src="https://img.shields.io/badge/MkDocs-%3E%3D1.6.1-526CFE?style=flat-square&logo=materialformkdocs&logoColor=white" alt="MkDocs">
  <img src="https://img.shields.io/badge/Material_for_MkDocs-%3E%3D9.6.0-3F51B5?style=flat-square" alt="Material for MkDocs">
  <img src="https://img.shields.io/badge/Mermaid-v11-FF3670?style=flat-square&logo=mermaid&logoColor=white" alt="Mermaid">
  <a href="https://opencity.id.vn/"><img src="https://img.shields.io/badge/Website-opencity.id.vn-0284c7?style=flat-square" alt="Website"></a>
  <a href="https://houhackathon-chp.github.io/opencity-documents/"><img src="https://img.shields.io/badge/Docs_Live-GitHub_Pages-10b981?style=flat-square" alt="Documentation"></a>
</p>

</div>

---

## Giới thiệu <a id="gioi-thieu"></a>

**OpenCity & DX-OS Documentation** là kho tài liệu kỹ thuật tập trung của toàn bộ hệ sinh thái **OpenCity & DX-OS** (`HouHackathon-CHP`, OLP 2026), bao phủ đầy đủ từ lõi hạ tầng ([dxos-core](https://github.com/HouHackathon-CHP/dxos-core)), dịch vụ nghiệp vụ & AI ([opencity-backend](https://github.com/HouHackathon-CHP/opencity-backend), [opencity-ai](https://github.com/HouHackathon-CHP/opencity-ai)) đến các ứng dụng đầu cuối ([opencity-frontend](https://github.com/HouHackathon-CHP/opencity-frontend), [opencity-mobile](https://github.com/HouHackathon-CHP/opencity-mobile)).

Tài liệu được xây dựng bằng **MkDocs** và **Material for MkDocs**, hỗ trợ song ngữ **Tiếng Việt (`/`) & English (`/en/`)**, sơ đồ kiến trúc **Mermaid v11**, chế độ sáng/tối và tìm kiếm toàn văn.

> **Xem trực tuyến trên GitHub Pages:** [https://houhackathon-chp.github.io/opencity-documents/](https://houhackathon-chp.github.io/opencity-documents/)

---

## Nội dung Tài liệu <a id="noi-dung"></a>

| Chuyên mục | Tài liệu chi tiết | Nội dung chính |
| --- | --- | --- |
| **Tổng quan** | [docs/index.md](docs/index.md) | Giới thiệu hệ sinh thái OpenCity & DX-OS, tầm nhìn và bản đồ phân hệ. |
| **Bắt đầu nhanh** | [Khởi chạy Local Stack](docs/getting-started/local-setup.md) | Hướng dẫn dựng toàn bộ Docker stack, smoke test và chạy Web/Mobile cục bộ. |
| **Lập trình với Core** | [Sổ tay tích hợp](docs/developers/index.md) · [English](docs/en/developers/index.md)<br>[Đặc tả gói](docs/developers/package-reference.md) · [BPMN](docs/developers/bpmn-reference.md) · [Connection](docs/developers/connections.md) | Hướng dẫn từ A–Z, bảng mọi trường/kiểu/giới hạn, JSON Schema và bundle tải về; kiểm chứng theo Core 1.4.0. |
| **Kiến trúc & Bảo mật** | [Kiến trúc 3 tầng & AI](docs/architecture/overview.md)<br>[Xác thực OIDC & Phân quyền RBAC](docs/architecture/auth-rbac.md)<br>[Lõi DX-OS Core](docs/core/dxos-core.md) | Mô hình 3 tầng Headless, luồng OIDC + PKCE qua Keycloak, Gateway, Data, Workflow & Object Store. |
| **Các Phân hệ OpenCity** | [Backend Domain API](docs/modules/backend-api.md)<br>[Dịch vụ AI (E5, PhoWhisper & VieNeu)](docs/modules/ai-service.md)<br>[Web Portal (React 19)](docs/modules/frontend-web.md)<br>[Ứng dụng Android (Kotlin)](docs/modules/mobile-app.md) | Đặc tả API, mô hình AI tiếng Việt, kiến trúc giao diện Web & ứng dụng Android bản địa. |
| **Vận hành & Cộng đồng** | [Kiểm thử & CI/CD](docs/operations/testing-cicd.md)<br>[Đóng góp, Bảo mật & Liên hệ](docs/operations/community.md) | Quy trình kiểm thử tự động, GitHub Actions, chính sách bảo mật và hướng dẫn đóng góp. |

---

## Công nghệ Sử dụng <a id="cong-nghe"></a>

| Thành phần | Công nghệ / Phiên bản | Vai trò |
| --- | --- | --- |
| **Static Site Generator** | `MkDocs >= 1.6.1` | Biên dịch Markdown thành trang tài liệu tĩnh tốc độ cao. |
| **Theme & UI** | `Material for MkDocs >= 9.6.0` | Giao diện hiện đại, hỗ trợ tab điều hướng, copy code, tìm kiếm và dark mode. |
| **Markdown Extensions** | `pymdown-extensions >= 10.14` | Hỗ trợ code highlight, tabbed content, admonition, emoji và bảng biểu. |
| **Diagrams** | `Mermaid v11` | Vẽ sơ đồ kiến trúc 3 tầng, luồng OIDC và luồng xử lý trực tiếp từ Markdown. |

---

## Cấu trúc Dự án <a id="cau-truc"></a>

```text
opencity-documents/
├── .github/               # Workflow kiểm tra build và triển khai GitHub Pages
├── docs/
│   ├── index.md           # Trang chủ tài liệu (Tiếng Việt)
│   ├── en/                # Phiên bản tài liệu tiếng Anh (/en/)
│   ├── getting-started/   # Hướng dẫn cài đặt & khởi chạy Local Stack
│   ├── architecture/      # Kiến trúc 3 tầng, AI & xác thực OIDC/RBAC
│   ├── core/              # Tài liệu kỹ thuật DX-OS Core
│   ├── developers/        # Tutorial và đặc tả ngôn ngữ gói/kết nối
│   ├── examples/          # Mã mẫu, bundle và BPMN được kiểm tra theo Core
│   ├── schemas/           # JSON Schema sinh từ model Core đã ghim
│   ├── modules/           # Tài liệu Backend, AI Service, Web Portal & Mobile App
│   ├── operations/        # Kiểm thử, CI/CD & cộng đồng
│   ├── assets/            # Hình ảnh và sơ đồ minh họa
│   └── stylesheets/       # CSS tùy chỉnh giao diện tài liệu
├── overrides/             # Template mở rộng cho Material for MkDocs
├── mkdocs.yml             # Cấu hình site, menu điều hướng, theme & plugins
├── requirements.txt       # Danh sách phụ thuộc Python (MkDocs & extensions)
├── CHANGELOG.md           # Lịch sử phiên bản tài liệu
├── CODE_OF_CONDUCT.md     # Quy tắc ứng xử cộng đồng
├── CONTRIBUTING.md        # Hướng dẫn đóng góp
├── SECURITY.md            # Chính sách báo cáo lỗ hổng bảo mật
├── NOTICE                 # Thông báo bản quyền Apache-2.0 & bên thứ 3
└── LICENSE                # Giấy phép Apache License 2.0
```

---

## Cài đặt & Chạy Local <a id="cai-dat"></a>

### 1. Tạo môi trường ảo và cài đặt phụ thuộc

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
```

### 2. Chạy máy chủ xem trước (Live Reload)

```powershell
.venv\Scripts\python -m mkdocs serve
```

Mở trình duyệt tại `http://127.0.0.1:8000` (hoặc dùng `--dev-addr 127.0.0.1:8002` nếu cổng `8000` đang được dùng bởi DX-OS API Gateway):

```powershell
.venv\Scripts\python -m mkdocs serve --dev-addr 127.0.0.1:8002
```

### 3. Kiểm tra build tĩnh (Strict Mode)

```powershell
.venv\Scripts\python -m mkdocs build --strict
```

---

## Thành viên Dự án & Đóng góp <a id="thanh-vien"></a>

<table>
  <tr>
    <td align="center">
      <a href="https://github.com/hieutnago">
        <img src="https://github.com/hieutnago.png" width="96px" alt="Trương Ngọc Hiểu"/><br>
        <sub><b>Trương Ngọc Hiểu</b></sub>
      </a>
    </td>
    <td align="center">
      <a href="https://github.com/blueMonkey23">
        <img src="https://avatars.githubusercontent.com/u/168514215?v=4" width="96px" alt="Trần Trọng Chiến"/><br>
        <sub><b>Trần Trọng Chiến</b></sub>
      </a>
    </td>
    <td align="center">
      <a href="https://github.com/ourstorycomic">
        <img src="https://avatars.githubusercontent.com/u/100331812?v=4" width="96px" alt="Nguyễn Hà Phương"/><br>
        <sub><b>Nguyễn Hà Phương</b></sub>
      </a>
    </td>
  </tr>
</table>

1. Fork repository và tạo nhánh mới từ `dev` (hoặc `main`): `git checkout -b docs/ten-cap-nhat`.
2. Chạy `.venv\Scripts\python -m mkdocs build --strict` để đảm bảo không có link hỏng hoặc cảnh báo build trước khi gửi Pull Request.

Phát hành theo giấy phép **Apache License 2.0** — xem [LICENSE](LICENSE), [NOTICE](NOTICE), [CONTRIBUTING.md](CONTRIBUTING.md), [SECURITY.md](SECURITY.md), [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) và [CHANGELOG.md](CHANGELOG.md).

- **Trang web chính thức:** [https://opencity.id.vn/](https://opencity.id.vn/)
- **Tài liệu trực tuyến:** [https://houhackathon-chp.github.io/opencity-documents/](https://houhackathon-chp.github.io/opencity-documents/)
- **Email hỗ trợ & liên hệ:** `hotro@opencity.id.vn`

## Tài liệu runtime và tích hợp ứng dụng

- [Kiến trúc và ranh giới ba tầng](docs/architecture/overview.md).
- [Thêm gói khai báo hoặc ứng dụng có code riêng](docs/architecture/application-integration.md).
- [Flowable, ClamAV và API core](docs/core/dxos-core.md).
- [Stack thử riêng](docs/getting-started/local-setup.md) và [kiểm thử/backup/restore](docs/operations/testing-cicd.md).

Các trang Việt–Anh mô tả chức năng trong mã nguồn, không cam kết môi trường production đã triển khai cùng phiên bản. Manifest không thay thế mọi nghiệp vụ chuyên ngành; core vẫn là PaaS headless.
